import pandas as pd, lightgbm as lgb
from sklearn.metrics import average_precision_score
from features import add_features, FEATURES

df = add_features(pd.read_csv("data/sim_v2.csv", parse_dates=["timestamp"]))
n = len(df); tr, te = df.iloc[:int(n * .6)], df.iloc[int(n * .8):]
print("fraud in train/test:", tr.is_fraud.sum(), te.is_fraud.sum())
m = lgb.LGBMClassifier(n_estimators=200, learning_rate=0.05, n_jobs=2, verbose=-1)
m.fit(tr[FEATURES], tr["is_fraud"])
p = m.predict_proba(te[FEATURES])[:, 1]
top = te.assign(p=p).nlargest(int(len(te) * 0.01), "p")
print("PR-AUC:", round(average_precision_score(te["is_fraud"], p), 4))
print("Recall in top 1%:", round(top["is_fraud"].sum() / te["is_fraud"].sum(), 4))