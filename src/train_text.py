import random, joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import classification_report
from messages import SCAM, LEGIT, make

rng = random.Random(0)
sc = [(t, 1) for t in SCAM]; lg = [(t, 0) for t in LEGIT]
rng.shuffle(sc); rng.shuffle(lg)
test_pairs, train_pairs = sc[:6] + lg[:6], sc[6:] + lg[6:]     # whole templates held out
Xtr, ytr = make(train_pairs, 60, rng); Xte, yte = make(test_pairs, 30, rng)
print("templates:", len(SCAM), "scam,", len(LEGIT), "safe | test messages:", len(Xte))

clf = make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True),
                    LogisticRegression(max_iter=1000, class_weight="balanced"))
clf.fit(Xtr, ytr)
print("Test on message templates the model has never seen:")
print(classification_report(yte, clf.predict(Xte), target_names=["safe", "scam"]))

Xall, yall = make(sc + lg, 60, rng)
clf.fit(Xall, yall)                                             # final model uses every template
joblib.dump(clf, "models/text_clf.joblib"); print("saved models/text_clf.joblib")