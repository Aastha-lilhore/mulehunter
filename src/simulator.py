import numpy as np
import pandas as pd

BASE = pd.Timestamp("2026-01-01")
COLS = ["timestamp", "sender", "receiver", "amount", "channel", "is_fraud", "ring_id", "fraud_type"]

def simulate_normal(n_users=50_000, n_merchants=2_000, days=30, seed=42):
    rng = np.random.default_rng(seed)
    lam = rng.lognormal(mean=-1.2, sigma=0.7, size=n_users)
    mu = rng.normal(6.0, 0.6, size=n_users)
    fav = rng.integers(0, n_merchants, size=(n_users, 5)) + n_users
    friends = rng.integers(0, n_users, size=(n_users, 4))
    counts = rng.poisson(lam * days)
    sender = np.repeat(np.arange(n_users), counts); m = len(sender)
    is_p2p = rng.random(m) < 0.3; use_fav = rng.random(m) < 0.8
    pick = rng.integers(0, 5, size=m)
    merchant = np.where(use_fav, fav[sender, pick], rng.integers(0, n_merchants, size=m) + n_users)
    receiver = np.where(is_p2p, friends[sender, pick % 4], merchant)
    receiver = np.where(receiver == sender, (receiver + 1) % n_users, receiver)
    w = np.array([1,1,1,1,1,2,3,5,6,7,7,8,8,7,6,6,6,7,8,9,9,8,5,2], dtype=float)
    hour = rng.choice(24, size=m, p=w / w.sum()); day = rng.integers(0, days, size=m)
    seconds = day * 86400 + hour * 3600 + rng.integers(0, 3600, size=m)
    amount = np.round(np.exp(mu[sender] + rng.normal(0, 0.8, size=m)), 2)
    df = pd.DataFrame({"timestamp": BASE + pd.to_timedelta(seconds, unit="s"), "sender": sender,
        "receiver": receiver, "amount": amount, "channel": np.where(is_p2p, "p2p", "merchant"),
        "is_fraud": 0, "ring_id": -1, "fraud_type": "none"})
    return df.sort_values("timestamp").reset_index(drop=True)

def _to_df(rows):
    f = pd.DataFrame(rows, columns=["sec", "sender", "receiver", "amount", "channel", "is_fraud", "ring_id", "fraud_type"])
    f["timestamp"] = BASE + pd.to_timedelta(f["sec"], unit="s")
    return f[COLS]

def inject_lookalikes(df, n_users, n_merchants, days=30, seed=11):
    rng = np.random.default_rng(seed); rows = []
    def pay(sec, s, r, a, ch="p2p"):
        rows.append((int(sec), int(s), int(r), round(float(a), 2), ch, 0, -1, "lookalike"))
    for _ in range(1500):                      # friends split a bill through one person
        org = int(rng.integers(0, n_users)); t = int(rng.integers(0, days)) * 86400 + int(rng.integers(8, 22)) * 3600
        total = 0.0
        for f in rng.integers(0, n_users, size=int(rng.integers(3, 9))):
            a = rng.uniform(200, 3000); pay(t + rng.integers(0, 3600), f, org, a); total += a
        pay(t + 3600 + rng.integers(600, 5400), org, n_users + int(rng.integers(0, n_merchants)),
            total * rng.uniform(0.9, 1.0), "merchant")
    for _ in range(300):                       # small shops: many in, one payout to supplier
        shop = int(rng.integers(0, n_users)); supplier = n_users + int(rng.integers(0, n_merchants))
        for day in rng.choice(days, size=10, replace=False):
            total = 0.0
            for c in rng.integers(0, n_users, size=int(rng.integers(5, 13))):
                a = float(np.exp(rng.normal(6.2, 0.7))); pay(day * 86400 + rng.integers(9 * 3600, 20 * 3600), c, shop, a); total += a
            pay(day * 86400 + 20 * 3600 + rng.integers(0, 3600), shop, supplier, total * rng.uniform(0.7, 0.9), "merchant")
    for _ in range(3000):                      # large one-off transfers (rent, fees)
        s = int(rng.integers(0, n_users)); r = int(rng.integers(0, n_users))
        if r == s: r = (r + 1) % n_users
        pay(rng.integers(0, days * 86400), s, r, rng.uniform(10000, 90000))
    return pd.concat([df, _to_df(rows)]).sort_values("timestamp").reset_index(drop=True)

def inject_mule_rings(df, n_users, n_merchants, n_rings=150, days=30, seed=7, stealth=0.5):
    rng = np.random.default_rng(seed)
    next_id = n_users + n_merchants; rows = []; ue = 0.0
    def acct():
        nonlocal next_id
        if rng.random() < ue: return int(rng.integers(0, n_users))
        next_id += 1; return next_id - 1
    def add(sec, a, b, amt, kind, r, fraud=1, ch="p2p"):
        rows.append((int(sec), int(a), int(b), round(float(amt), 2), ch, fraud, r, kind))
    for r in range(n_rings):
        s = float(rng.choice(stealth)) if isinstance(stealth, (list, tuple)) else stealth
        lo, hi = 3000 * (1 - s) + 300 * s, 40000 * (1 - s) + 3000 * s
        dmax = int(1800 * (1 - s) + 6 * 3600 * s); ue = 0.6 * s
        t0 = int(rng.integers(1, days - 2)) * 86400 + int(rng.choice([1, 2, 3, 4, 10, 15, 22, 23])) * 3600 + int(rng.integers(0, 3600))
        n1, n2 = int(rng.integers(2, 5 + int(2 * s))), int(rng.integers(2, 5 + int(2 * s)))
        collector = acct(); layer1 = [acct() for _ in range(n1)]; layer2 = [acct() for _ in range(n2)]; cashout = acct()
        for m in [collector] + layer1 + layer2 + [cashout]:
            if rng.random() < s:
                for _ in range(int(rng.integers(2, 7))):
                    add(rng.integers(0, t0), m, n_users + int(rng.integers(0, n_merchants)),
                        np.exp(rng.normal(6.0, 0.6)), "none", -1, fraud=0, ch="merchant")
        total, last = 0.0, t0
        for v in rng.integers(0, n_users, size=int(rng.integers(3, 11))):
            amt = rng.uniform(lo, hi); ts = t0 + int(rng.integers(0, int(4 * 3600 * (1 + 2 * s))))
            add(ts, v, collector, amt, "scam_in", r); total += amt; last = max(last, ts)
        shares = rng.dirichlet(np.ones(n1)) * total * 0.98; recv2 = {m: 0.0 for m in layer2}; t1 = last
        for m1, a1 in zip(layer1, shares):
            ts = last + int(rng.integers(120, dmax)); t1 = max(t1, ts)
            add(ts, collector, m1, a1, "mule_hop", r)
            m2 = int(rng.choice(layer2)); ts2 = ts + int(rng.integers(60, dmax))
            add(ts2, m1, m2, a1 * 0.98, "mule_hop", r); recv2[m2] += a1 * 0.98; t1 = max(t1, ts2)
        for m2, a2 in recv2.items():
            if a2 > 0: add(t1 + int(rng.integers(60, dmax)), m2, cashout, a2 * 0.97, "cash_out", r)
    return pd.concat([df, _to_df(rows)]).sort_values("timestamp").reset_index(drop=True)

if __name__ == "__main__":
    n_users, n_merchants = 50_000, 2_000
    df = simulate_normal(n_users, n_merchants)
    df = inject_lookalikes(df, n_users, n_merchants)
    df = inject_mule_rings(df, n_users, n_merchants, stealth=0.6)
    print(df.shape, "| fraud rate:", round(df["is_fraud"].mean(), 5))
    print(df["fraud_type"].value_counts())
    df.to_csv("data/sim_v2.csv", index=False)