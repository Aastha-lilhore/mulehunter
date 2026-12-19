import pandas as pd, joblib, lightgbm as lgb
from features import add_features, FEATURES

df = add_features(pd.read_csv("data/sim_v2.csv", parse_dates=["timestamp"]))
tr = df.iloc[:int(len(df) * 0.8)]
m = lgb.LGBMClassifier(n_estimators=300, learning_rate=0.05, n_jobs=2, verbose=-1)
m.fit(tr[FEATURES], tr["is_fraud"])
joblib.dump(m, "models/lgb_v1.joblib")
print("saved models/lgb_v1.joblib")