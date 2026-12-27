import os
import pandas as pd
os.makedirs("deploy", exist_ok=True)
df = pd.read_csv("data/sim_v2.csv", usecols=["timestamp", "sender", "receiver"], parse_dates=["timestamp"])
df = df.sort_values("timestamp", kind="stable").iloc[:int(len(df) * 0.8)].tail(40000)
df.to_csv("deploy/warm.csv.gz", index=False)
print(len(df), "rows saved to deploy/warm.csv.gz")
