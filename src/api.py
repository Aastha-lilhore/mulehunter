import os, time
from collections import defaultdict, deque
from datetime import datetime
from typing import Literal
import joblib, numpy as np, pandas as pd
from fastapi import FastAPI, HTTPException, Path, Query, Request
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, func, or_
from sqlalchemy.orm import declarative_base, sessionmaker
from features import FEATURES
from textcheck import check as check_text

EPOCH = datetime(1970, 1, 1)
MAX_ROWS = int(os.getenv("MAX_ROWS", "200000"))      # stop saving payments after this many
MAX_PAIRS = int(os.getenv("MAX_PAIRS", "3000000"))   # stop growing the in-memory history after this
RATE_LIMIT = int(os.getenv("RATE_LIMIT", "0"))       # POST requests per minute per visitor, 0 = off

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
with Session() as _s:
    rows_added = _s.query(func.count(Txn.id)).scalar() or 0

class Payment(BaseModel):
    timestamp: datetime
    sender: int = Field(ge=0, le=10_000_000)
    receiver: int = Field(ge=0, le=10_000_000)
    amount: float = Field(gt=0, le=10_000_000)
    channel: Literal["p2p", "merchant"] = "p2p"

class Message(BaseModel):
    text: str = Field(min_length=1, max_length=2000)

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

def warm_start(path=os.getenv("WARM_PATH", "data/sim_v2.csv"), frac=float(os.getenv("WARM_FRAC", "0.8"))):
    h = pd.read_csv(path, usecols=["timestamp", "sender", "receiver"], parse_dates=["timestamp"])
    h = h.sort_values("timestamp", kind="stable").iloc[:int(len(h) * frac)]
    secs = (h["timestamp"] - pd.Timestamp("1970-01-01")).dt.total_seconds().values
    for s, r, t in zip(h["sender"].values, h["receiver"].values, secs):
        store.add(int(s), int(r), float(t))
    print("warm start:", len(h), "payments loaded")

warm_start()

app = FastAPI(title="MuleHunter scoring API")
HITS = defaultdict(deque)

@app.middleware("http")
async def guard(request: Request, call_next):
    if RATE_LIMIT > 0 and request.method == "POST":
        fwd = request.headers.get("x-forwarded-for")
        ip = (fwd.split(",")[-1].strip() if fwd else (request.client.host if request.client else "unknown"))
        now = time.time(); q = HITS[ip]
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) >= RATE_LIMIT:
            return JSONResponse({"detail": "Too many requests. Please slow down."}, status_code=429)
        q.append(now)
        if len(HITS) > 10000:
            HITS.clear()
    resp = await call_next(request)
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "no-referrer"
    return resp

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/score")
def score(p: Payment):
    global rows_added
    if p.timestamp.tzinfo is not None:
        p.timestamp = p.timestamp.replace(tzinfo=None)
    if not 2000 <= p.timestamp.year <= 2100:
        raise HTTPException(status_code=422, detail="Timestamp out of range")
    f = store.features(p)
    risk = float(model.predict_proba(pd.DataFrame([f])[FEATURES])[0, 1])
    decision = "block_review" if risk >= 0.7 else "review" if risk >= 0.3 else "allow"
    if rows_added < MAX_ROWS:
        with Session() as s:
            s.add(Txn(ts=p.timestamp, sender=p.sender, receiver=p.receiver, amount=p.amount,
                      channel=p.channel, risk=risk, decision=decision))
            s.commit()
        rows_added += 1
    if len(store.pair) < MAX_PAIRS:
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
def alerts(limit: int = Query(20, ge=1, le=500)):
    with Session() as s:
        rows = s.query(Txn).filter(Txn.decision != "allow").order_by(Txn.risk.desc()).limit(limit).all()
        return [{"id": r.id, "sender": r.sender, "receiver": r.receiver, "amount": r.amount,
                 "risk": round(r.risk, 4), "decision": r.decision, "ts": r.ts.isoformat()} for r in rows]

@app.get("/graph/{account}")
def graph(account: int = Path(ge=0, le=10_000_000), depth: int = Query(4, ge=1, le=6), min_risk: float = Query(0.02, ge=0, le=1)):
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