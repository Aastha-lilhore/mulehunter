import os, re, joblib

MODEL = joblib.load("models/text_clf.joblib") if os.path.exists("models/text_clf.joblib") else None

SIGNALS = [
 ("Contains a link", r"https?://|bit\.ly|www\."),
 ("Creates urgency or threatens to cut service", r"\b(urgent|urgently|immediately|tonight|abhi|turant|expire|blocked|freeze|suspended|deactivated|warna|band ho|aaj hi|aaj raat)\b|तुरंत|आज|within \d+ (hours|minutes)"),
 ("Asks you to update or verify details", r"\b(update|verify)\b.{0,30}\b(now|abhi|karo|karein|here|link)\b"),
 ("Asks for money or a fee", r"\b(fee|fees|registration|return|wapas|bhej do|bhejo)\b"),
 ("Asks you to share an OTP or PIN", r"(share|send|tell|give|bataiye|bhejo)\b.{0,30}\b(otp|pin)\b|\b(otp|pin)\b.{0,25}\b(bataiye|bhejo|batao)|pin daalo"),
 ("Promises a prize or refund", r"\b(won|lucky draw|jeeta|refund|congratulations|badhai)\b"),
 ("Claims to be bank staff", r"customer care|bank se bol|se bol raha"),
]

def check(text):
    if MODEL is None:
        raise RuntimeError("Run python src/train_text.py first")
    p = float(MODEL.predict_proba([text])[0, 1])
    label = "scam" if p >= 0.7 else "suspicious" if p >= 0.4 else "safe"
    flags = [name for name, rx in SIGNALS if re.search(rx, text, re.IGNORECASE)]
    return {"scam_probability": round(p, 3), "label": label, "signals": flags}