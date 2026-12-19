import pandas as pd, requests

df = pd.read_csv("data/sim_v2.csv", parse_dates=["timestamp"]).sort_values("timestamp", kind="stable").reset_index(drop=True)
i0 = int(len(df) * 0.8)
rings = df[df.ring_id >= 0].groupby("ring_id")["timestamp"].agg(["min", "max"])
rid = rings[rings["min"] > df["timestamp"].iloc[i0] + pd.Timedelta(hours=1)].index[0]
end = rings.loc[rid, "max"] + pd.Timedelta(minutes=30)
win = df.iloc[i0:][df.iloc[i0:]["timestamp"] <= end]
print("ring", rid, "| payments to replay:", len(win))

http = requests.Session(); out = []
for r in win.itertuples():
    resp = http.post("http://127.0.0.1:8000/score", json={
        "timestamp": r.timestamp.isoformat(), "sender": int(r.sender), "receiver": int(r.receiver),
        "amount": float(r.amount), "channel": r.channel}).json()
    out.append((r.is_fraud, resp["risk"], resp["decision"]))

res = pd.DataFrame(out, columns=["is_fraud", "risk", "decision"])
print("avg risk, fraud payments:", round(res[res.is_fraud == 1].risk.mean(), 3))
print("avg risk, normal payments:", round(res[res.is_fraud == 0].risk.mean(), 4))
print("fraud flagged:", round((res[res.is_fraud == 1].decision != "allow").mean(), 3))
print("normal flagged:", round((res[res.is_fraud == 0].decision != "allow").mean(), 4))