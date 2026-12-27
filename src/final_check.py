import sys, requests
BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000").rstrip("/")
ok = True

def check(name, cond, extra=""):
    global ok
    print("PASS" if cond else "FAIL", "-", name, extra)
    ok = ok and cond

def get(p): return requests.get(BASE + p, timeout=120)
def post(p, body): return requests.post(BASE + p, json=body, timeout=120)

r = get("/health"); check("health", r.status_code == 200)
r = get("/"); check("dashboard page", r.status_code == 200 and "MuleHunter" in r.text)
r = get("/stats"); check("stats", r.status_code == 200 and "scored" in r.json())
r = get("/alerts?limit=5"); check("alerts", r.status_code == 200 and isinstance(r.json(), list))
check("alerts limit capped", get("/alerts?limit=100000").status_code == 422)
check("graph rejects bad account", get("/graph/-5").status_code == 422)
good = {"timestamp": "2026-01-29T14:30:00", "sender": 123, "receiver": 51000, "amount": 450, "channel": "merchant"}
r = post("/score", good); check("score a normal payment", r.status_code == 200 and 0 <= r.json()["risk"] <= 1)
check("score rejects bad channel", post("/score", {**good, "channel": "hack"}).status_code == 422)
check("score rejects negative amount", post("/score", {**good, "amount": -5}).status_code == 422)
check("score rejects huge amount", post("/score", {**good, "amount": 1e12}).status_code == 422)
scam = "Aapka Paytm KYC pending hai, aaj hi update karo warna wallet band ho jayega http://kyc-update.in"
safe = "Bhai kal ka movie plan pakka hai, 7 baje milte hain"
r = post("/check_message", {"text": scam}); check("scam message flagged", r.status_code == 200 and r.json()["label"] in ("scam", "suspicious"), r.text[:80])
r = post("/check_message", {"text": safe}); check("safe message is safe", r.status_code == 200 and r.json()["label"] == "safe", r.text[:80])
check("long message rejected", post("/check_message", {"text": "a" * 5000}).status_code == 422)
check("empty message rejected", post("/check_message", {"text": ""}).status_code == 422)
h = get("/health").headers
check("security headers", h.get("X-Content-Type-Options") == "nosniff" and h.get("X-Frame-Options") == "DENY")
print("\nALL CHECKS PASSED" if ok else "\nSOME CHECKS FAILED")