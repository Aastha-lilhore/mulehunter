from datetime import datetime
import joblib, numpy as np, pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, func, or_
from sqlalchemy.orm import declarative_base, sessionmaker
from features import FEATURES
from textcheck import check as check_text
import os

EPOCH = datetime(1970, 1, 1)

model = joblib.load("models/lgb_v1.joblib")
DB_URL = os.getenv("DATABASE_URL", "sqlite:///mulehunter.db")
engine = create_engine(DB_URL, connect_args={"check_same_thread": False} if DB_URL.startswith("sqlite") else {})
Base = declarative_base()

class Txn(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True)
    ts = Column(DateTime)
    sender = Column(Integer)
    receiver = Column(Integer)
    amount = Column(Float)
    channel = Column(String)
    risk = Column(Float)
    decision = Column(String)

Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

class Payment(BaseModel):
    timestamp: datetime
    sender: int
    receiver: int
    amount: float
    channel: str = "p2p"

class Message(BaseModel):
    text: str

class FeatureStore:
    def __init__(self):
        self.sent, self.recv, self.pair, self.last = {}, {}, {}, {}
    def features(self, p):
        t = (p.timestamp - EPOCH).total_seconds(); last = self.last.get(p.sender)
        return {"log_amt": float(np.log1p(p.amount)), "hour": p.timestamp.hour,
                "is_p2p": int(p.channel == "p2p"),
                "src_cnt": self.sent.get(p.sender, 0), "dst_cnt": self.recv.get(p.receiver, 0),
                "pair_cnt": self.pair.get((p.sender, p.receiver), 0),
                "secs_since_src": -1.0 if last is None else float(t - last),
                "src_recv_before": self.recv.get(p.sender, 0),
                "dst_sent_before": self.sent.get(p.receiver, 0)}
    def add(self, s, r, t):
        self.sent[s] = self.sent.get(s, 0) + 1
        self.recv[r] = self.recv.get(r, 0) + 1
        k = (s, r); self.pair[k] = self.pair.get(k, 0) + 1
        self.last[s] = t
    def update(self, p):
        self.add(p.sender, p.receiver, (p.timestamp - EPOCH).total_seconds())

store = FeatureStore()

def warm_start(path="data/sim_v2.csv", frac=0.8):
    h = pd.read_csv(path, usecols=["timestamp", "sender", "receiver"], parse_dates=["timestamp"])
    h = h.sort_values("timestamp", kind="stable").iloc[:int(len(h) * frac)]
    secs = (h["timestamp"] - pd.Timestamp("1970-01-01")).dt.total_seconds().values
    for s, r, t in zip(h["sender"].values, h["receiver"].values, secs):
        store.add(int(s), int(r), float(t))
    print("warm start:", len(h), "payments loaded")

warm_start()

app = FastAPI(title="MuleHunter scoring API")

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/score")
def score(p: Payment):
    f = store.features(p)
    risk = float(model.predict_proba(pd.DataFrame([f])[FEATURES])[0, 1])
    decision = "block_review" if risk >= 0.7 else "review" if risk >= 0.3 else "allow"
    with Session() as s:
        s.add(Txn(ts=p.timestamp, sender=p.sender, receiver=p.receiver, amount=p.amount,
                  channel=p.channel, risk=risk, decision=decision))
        s.commit()
    store.update(p)
    return {"risk": round(risk, 4), "decision": decision, "features": f}

@app.post("/check_message")
def check_message(m: Message):
    if not m.text.strip():
        raise HTTPException(status_code=400, detail="Empty message")
    try:
        return check_text(m.text)
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))

@app.get("/stats")
def stats():
    with Session() as s:
        total = s.query(func.count(Txn.id)).scalar()
        flagged = s.query(func.count(Txn.id)).filter(Txn.decision != "allow").scalar()
        high = s.query(func.count(Txn.id)).filter(Txn.decision == "block_review").scalar()
    return {"scored": total, "alerts": flagged, "high": high}

@app.get("/alerts")
def alerts(limit: int = 20):
    with Session() as s:
        rows = s.query(Txn).filter(Txn.decision != "allow").order_by(Txn.risk.desc()).limit(limit).all()
        return [{"id": r.id, "sender": r.sender, "receiver": r.receiver, "amount": r.amount,
                 "risk": round(r.risk, 4), "decision": r.decision, "ts": r.ts.isoformat()} for r in rows]

@app.get("/graph/{account}")
def graph(account: int, depth: int = 4, min_risk: float = 0.02):
    seen, frontier, edges = {account}, {account}, {}
    with Session() as s:
        for _ in range(depth):
            nxt = set()
            for n in frontier:
                rows = (s.query(Txn).filter(or_(Txn.sender == n, Txn.receiver == n), Txn.risk >= min_risk)
                        .order_by(Txn.risk.desc()).limit(30).all())
                for r in rows:
                    edges[r.id] = r
                    for m in (r.sender, r.receiver):
                        if m not in seen:
                            seen.add(m); nxt.add(m)
            frontier = nxt
            if len(seen) > 60:
                break
        if not edges:
            return {"nodes": [], "edges": [], "max_risk": 0, "summary": "No linked suspicious payments found."}
        node_risk = {}
        for r in edges.values():
            for m in (r.sender, r.receiver):
                node_risk[m] = max(node_risk.get(m, 0), r.risk)
        total = sum(r.amount for r in edges.values())
        times = [r.ts for r in edges.values()]
        mins = int((max(times) - min(times)).total_seconds() // 60)
        top = max(edges.values(), key=lambda r: r.risk)
        summary = (f"{len(node_risk)} accounts and {len(edges)} flagged payments are linked. "
                   f"About Rs {total:,.0f} moved over {mins} minutes. "
                   f"Highest-risk payment: account {top.sender} to account {top.receiver} (risk {top.risk:.2f}).")
        return {"nodes": [{"id": n, "risk": round(v, 3)} for n, v in node_risk.items()],
                "edges": [{"source": r.sender, "target": r.receiver, "amount": r.amount, "risk": round(r.risk, 3)}
                          for r in edges.values()],
                "max_risk": round(top.risk, 3), "summary": summary}