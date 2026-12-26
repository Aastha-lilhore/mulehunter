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
 "Your SIM will be deactivated in 2 hours. Verify Aadhaar now: {link}",
 "Aapka SIM band ho jayega. Abhi Aadhaar verify karo {link}",
 "Loan approved Rs {amt} without documents! Pay processing fee Rs {fee} to receive.",
 "Instant loan mil jayega bina documents ke. Pehle processing fee Rs {fee} bhejo.",
 "Hi, I am your relative in trouble, send Rs {amt} urgently on {upi}, will explain later.",
 "Beta main hospital me hu, turant Rs {amt} bhej do {upi} par, baad me batata hu.",
 "Income tax refund of Rs {amt} approved. Update your bank details here {link}",
 "Aapke Aadhaar se illegal activity hui hai. Police case se bachne ke liye {phone} par call karein.",
 "Dear user, your PAN card will be suspended. Update now at {link}",
 "Free recharge Rs {amt} offer! Click {link} and enter your UPI PIN to claim.",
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
 "Your {bank} account ending 4321 was credited with Rs {amt} on {day}. Thank you for banking with us.",
 "Dear customer, your KYC is updated successfully. No further action needed.",
 "Hi, this is a reminder for your appointment on {day}. Reply YES to confirm.",
 "Your {bank} credit card bill of Rs {amt} is due on {day}. Pay via the official {bank} app.",
 "Order delivered. Rate your experience in the app.",
 "Aapke {bank} account me Rs {amt} credit hua hai. Dhanyavaad.",
 "Kal office ka kaam khatam karke call karta hu.",
 "Happy birthday! Let's celebrate this weekend.",
 "Your cab is arriving in 3 minutes. The driver will call you on reaching.",
 "Aapki train ki ticket confirm ho gayi hai. PNR details app me dekhein.",
 "Hi, can you send me the notes for today's class? I will return the book tomorrow.",
 "Your electricity payment of Rs {amt} was received. Thank you.",
 "Bhai, party ke liye Rs {amt} UPI kar diya, check kar le.",
 "Your OTP for login is {otp}. Valid for 10 minutes. Never share it.",
 "Your Aadhaar update request has been received. You will be notified by SMS.",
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