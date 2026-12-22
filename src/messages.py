BANKS = ["SBI", "HDFC", "ICICI", "Axis Bank", "PNB"]
DAYS = ["Monday", "Tuesday", "Friday", "Sunday", "30 Jan"]

SCAM = [
 "Dear customer, your {bank} account will be blocked today. Complete KYC now: {link}",
 "Aapka {bank} KYC expire ho gaya hai. Account band hone se bachane ke liye abhi update karein {link}",
 "आपका {bank} खाता आज बंद हो जाएगा। KYC अपडेट करने के लिए यहाँ क्लिक करें {link}",
 "Congratulations! You won Rs {amt} in lucky draw. Claim now: {link}",
 "Badhai ho! Aapne Rs {amt} ka lucky draw jeeta hai. Paisa lene ke liye {link} par click karo",
 "Work from home job! Earn Rs {amt} daily. Just pay registration fee Rs {fee} on {link}",
 "Ghar baithe kamao Rs {amt} roz. Registration fees Rs {fee} UPI par bhejo, job pakki",
 "Your electricity will be disconnected tonight. Call {phone} now and pay pending bill",
 "Bijli bill pending hai, aaj raat connection kat jayega. Turant {phone} par call karein",
 "I am from {bank} customer care. Please share the OTP sent to your phone to stop the fraud on your card",
 "Sir main {bank} se bol raha hu, aapke card pe fraud hua hai. OTP bataiye warna account freeze ho jayega",
 "I sent you Rs {amt} by mistake. Please return it urgently to this UPI id {upi}",
 "Galti se aapke account me Rs {amt} chale gaye, please wapas bhej do {upi} par",
 "Your refund of Rs {amt} is pending. Accept the collect request on UPI to receive it",
 "Refund Rs {amt} aapko milega. UPI collect request accept karo aur PIN daalo",
 "Parcel on hold, customs fee Rs {fee} due. Pay at {link} or it will be returned",
]

LEGIT = [
 "Rs {amt} debited from your {bank} account on {day}. If not you, call the number on your card.",
 "{bank}: Rs {amt} credited to your account. Available balance updated.",
 "Your OTP is {otp}. Do not share it with anyone, including {bank} staff.",
 "Aapka OTP {otp} hai. Ise kisi ke saath share na karein.",
 "Your order has been shipped and will arrive on {day}. Track it in the app.",
 "Aapka order {day} tak pahunch jayega. App me track karein.",
 "Reminder: your electricity bill of Rs {amt} is due on {day}. Pay through the official app.",
 "Bhai kal shaam 6 baje milte hain, chai pe. Aate time doodh le aana",
 "Meeting moved to 4 pm tomorrow. Please confirm.",
 "Mummy ne bola Rs {amt} bhej dena grocery ke liye, jab free ho tab",
 "Thanks for dinner yesterday! I will send my share of Rs {amt} tonight.",
 "Dost, tera Rs {amt} kal wapas kar dunga, salary aate hi",
 "Your {bank} statement for this month is ready. View it in the app.",
 "Interview scheduled on {day} at 11 am. Please carry your documents.",
]

def fill(t, rng):
    return t.format(
        bank=rng.choice(BANKS), amt=rng.choice([500, 999, 2500, 10000, 49999, 150000]),
        fee=rng.choice([199, 499, 999, 1500]),
        link="http://bit.ly/" + "".join(rng.choices("abcdefghijk", k=6)),
        phone="".join(rng.choices("0123456789", k=10)),
        upi=rng.choice(["rahul", "amit", "priya", "care"]) + str(rng.randint(10, 99)) + "@upi",
        otp=rng.randint(100000, 999999), day=rng.choice(DAYS))

def make(pairs, n_each, rng):
    X, y = [], []
    for t, label in pairs:
        for _ in range(n_each):
            X.append(fill(t, rng)); y.append(label)
    return X, y