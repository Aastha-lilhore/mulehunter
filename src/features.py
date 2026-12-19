import numpy as np
import pandas as pd

def count_prior(query, event, n):
    acc = np.concatenate([query, event]); rows = np.concatenate([np.arange(n), np.arange(n)])
    typ = np.concatenate([np.zeros(n, "int8"), np.ones(n, "int8")])
    order = np.lexsort((typ, rows, acc)); a, t = acc[order], typ[order]
    cs = np.cumsum(t); starts = np.r_[True, a[1:] != a[:-1]]
    base = np.maximum.accumulate(np.where(starts, cs - t, 0))
    out = np.empty(2 * n, dtype="int32"); out[order] = cs - base
    return out[:n]

FEATURES = ["log_amt", "hour", "is_p2p", "src_cnt", "dst_cnt", "pair_cnt",
            "secs_since_src", "src_recv_before", "dst_sent_before"]

def add_features(df):
    df = df.sort_values("timestamp").reset_index(drop=True)
    n = len(df); s, d = df["sender"].values, df["receiver"].values
    df["log_amt"] = np.log1p(df["amount"]); df["hour"] = df["timestamp"].dt.hour
    df["is_p2p"] = (df["channel"] == "p2p").astype(int)
    df["src_cnt"] = df.groupby("sender").cumcount(); df["dst_cnt"] = df.groupby("receiver").cumcount()
    df["pair_cnt"] = df.groupby(["sender", "receiver"]).cumcount()
    df["secs_since_src"] = df.groupby("sender")["timestamp"].diff().dt.total_seconds().fillna(-1)
    df["src_recv_before"] = count_prior(s, d, n); df["dst_sent_before"] = count_prior(d, s, n)
    return df