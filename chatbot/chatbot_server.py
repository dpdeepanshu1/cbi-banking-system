from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import re

app = Flask(__name__)
CORS(app)

BANKING_API = "https://cbi-banking-system.onrender.com"

# ── Intent patterns ──────────────────────────────────────────────────────────
INTENTS = {
    'balance': [
        r'balance', r'kitna paisa', r'how much money', r'account mein',
        r'check balance', r'balance batao', r'balance enquiry', r'paisa kitna'
    ],
    'statement': [
        r'statement', r'transaction', r'history', r'recent', r'last \d+',
        r'mini statement', r'transactions dikhao', r'statement dikhao'
    ],
    'loan': [
        r'loan', r'home loan', r'personal loan', r'mudra', r'kcc',
        r'kishan', r'education loan', r'vehicle loan', r'car loan',
        r'qarz', r'udhar'
    ],
    'interest': [
        r'interest', r'interest rate', r'fd rate', r'byaj',
        r'byaj dar', r'rate', r'fd interest', r'savings rate'
    ],
    'transfer': [
        r'transfer', r'send money', r'neft', r'rtgs', r'imps',
        r'paisa bhejo', r'fund transfer', r'money transfer'
    ],
    'upi': [
        r'upi', r'bhim', r'cent upi', r'qr code', r'upi id',
        r'upi payment', r'upi se'
    ],
    'account_open': [
        r'open account', r'new account', r'account kholna',
        r'account open', r'savings account open', r'create account'
    ],
    'block_card': [
        r'block card', r'card lost', r'card stolen', r'card block',
        r'hotlist', r'card kho gaya', r'card band', r'debit card block'
    ],
    'atm': [
        r'atm', r'cash machine', r'nearest atm', r'atm location',
        r'atm near', r'atm kahan'
    ],
    'greet': [
        r'^hi$', r'^hello$', r'^hey$', r'namaste', r'^help$',
        r'good morning', r'good afternoon', r'good evening', r'^start$'
    ],
    'bye': [
        r'^bye$', r'^goodbye$', r'thank you', r'thanks', r'^exit$',
        r'shukriya', r'dhanyawad', r'that.?s all'
    ],
    'cent_neo': [
        r'cent neo', r'digital loan', r'online loan', r'instant loan',
        r'digital lending'
    ]
}

RESPONSES = {
    'greet': """🏦 *Namaste! I am CENT*
Central Bank of India's Virtual Assistant

I can help you with:
✅ Account balance & statement
✅ Loans (Home, Personal, MUDRA, KCC)
✅ Interest rates & deposits
✅ Fund transfer (NEFT/RTGS/UPI)
✅ Card blocking & account opening

_Type your question or tap a button below_ 👇""",

    'loan': """🏠 *CBI Loan Products:*

- *Home Loan* — from 8.50% p.a., up to 30 years
- *Personal Loan* — up to ₹10 lakhs, quick disbursal
- *Digital MUDRA Loan* — up to ₹10 lakhs (via Cent NEO)
- *Kishan Credit Card (KCC)* — for farmers (via Cent NEO)
- *Education Loan* — up to ₹20 lakhs
- *Vehicle Loan* — new & used vehicles

🚀 Apply digitally via *Cent NEO* — our AI-powered platform!

Want EMI details or eligibility info?""",

    'interest': """💰 *Current Interest Rates (approx):*

*Deposits:*
- Savings Account: 4.00% p.a.
- FD (1-2 years): 6.75% p.a.
- FD (2-3 years): 7.00% p.a.
- Senior Citizen: Extra 0.50%

*Loans:*
- Home Loan: 8.50% p.a. onwards
- Personal Loan: 11.00% p.a. onwards
- MUDRA Loan: 10.00% p.a. onwards

⚠️ Visit centralbank.bank.in for latest rates""",

    'transfer': """💸 *Fund Transfer Options:*

- *NEFT* — 24x7, any amount, 30 min settlement
- *RTGS* — ₹2 lakh+, real-time, 24x7
- *IMPS* — Instant, any amount, 24x7
- *UPI* — Instant via mobile app

*Charges:* NEFT/RTGS via internet banking = FREE ✅

Use Cent Mobile app for transfers!""",

    'upi': """📱 *BHIM Cent UPI — How to use:*

1. Download *Cent Mobile* app
2. Register with your CBI account
3. Create UPI ID (e.g. yourname@cbi)
4. Send & receive money instantly!

*Benefits:*
✅ 24x7 including holidays
✅ Zero charges
✅ Up to ₹1 lakh per transaction
✅ Scan QR at any shop""",

    'account_open': """📝 *Open a CBI Account:*

*Online (Cent Mobile app):*
1. Download Cent Mobile
2. Click 'Open Account'
3. Complete Video KYC
4. Done — account opened instantly! ✅

*At Branch — Documents needed:*
- Aadhaar card (original)
- PAN card
- Passport size photo
- Initial deposit (min ₹500)

Want me to create a demo account?""",

    'block_card': """🔴 *Block Your Debit Card Immediately:*

1. *SMS:* BLOCK to 9223008486
2. *Toll-free:* 1800-22-1911 (24x7)
3. *Cent Mobile App:* Settings → Card → Block
4. *Internet Banking:* Cards → Hotlist

⚠️ Suspected fraud? Also report at cybercrime.gov.in

Stay safe! Is this due to loss or fraud?""",

    'atm': """🏧 *Find Nearest CBI ATM:*

- Open *Cent Mobile* app → ATM Locator
- Visit centralbank.bank.in → Branch/ATM
- Google Maps: Search "Central Bank of India ATM"

*ATM Helpline:* 1800-22-1911

CBI has 4500+ ATMs across India 🇮🇳""",

    'cent_neo': """🚀 *Cent NEO — Digital Lending Platform*

CBI's AI-powered loan platform:
✅ Zero branch visit needed
✅ Instant approval (minutes, not days!)
✅ Products: MUDRA, KCC, Personal Loans
✅ Digital KYC

🏆 Won *SKOCH Gold Award 2024*

Apply at: centralbank.bank.in/cent-neo""",

    'bye': """Thank you for banking with Central Bank of India! 🙏

*For urgent help:*
📞 Toll-free: 1800-22-1911
🌐 centralbank.bank.in

Have a great day! — CENT 🏦""",

    'fallback': """I didn't quite understand that. 🤔

I can help with:
- Balance & statement — say *"balance CBI001001"*
- Loans — say *"loan information"*
- Transfers — say *"how to transfer"*
- Block card — say *"block my card"*

Or call *1800-22-1911* (Toll-free, 24x7)"""
}

def extract_account(text):
    """Extract account number from text"""
    patterns = [
        r'CBI\d{6,}',
        r'cbi\d{6,}',
        r'\b\d{10,}\b'
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group().upper()
    return None

def detect_intent(text):
    """Simple pattern-based intent detection"""
    text_lower = text.lower().strip()
    
    scores = {}
    for intent, patterns in INTENTS.items():
        score = 0
        for pattern in patterns:
            if re.search(pattern, text_lower):
                score += 1
        if score > 0:
            scores[intent] = score
    
    if not scores:
        return 'fallback'
    return max(scores, key=scores.get)

def get_balance(account_number):
    """Fetch live balance from Spring Boot API"""
    try:
        r = requests.get(
            f"{BANKING_API}/api/accounts/{account_number}/balance",
            timeout=10
        )
        data = r.json()
        if data.get('success'):
            d = data['data']
            return (
                f"✅ *Balance Enquiry*\n\n"
                f"👤 {d.get('accountHolder')}\n"
                f"🏦 Account: {d.get('accountNumber')}\n"
                f"💰 Balance: *₹{float(d.get('balance',0)):,.2f}*\n\n"
                f"_Live data from CBI Banking System_\n"
                f"Would you like to see recent transactions?"
            )
        else:
            return f"❌ {data.get('message','Account not found')}\n\nTry: CBI001001, CBI001002, CBI001003"
    except Exception as e:
        return f"⚠️ Cannot connect to banking system.\nCall 1800-22-1911 for balance info."

def get_statement(account_number):
    """Fetch mini statement from Spring Boot API"""
    try:
        r = requests.get(
            f"{BANKING_API}/api/reports/statement/{account_number}",
            timeout=10
        )
        data = r.json()
        if data.get('success'):
            d = data['data']
            txns = d.get('transactions', [])
            holder = d.get('accountHolder', '')
            balance = d.get('currentBalance', 0)

            if not txns:
                return (
                    f"📋 *Statement — {account_number}*\n"
                    f"👤 {holder}\n"
                    f"💰 Balance: ₹{float(balance):,.2f}\n\n"
                    f"No transactions yet.\nMake a deposit to get started!"
                )

            msg = (
                f"📋 *Mini Statement — {account_number}*\n"
                f"👤 {holder} | ₹{float(balance):,.2f}\n"
                f"{'─'*30}\n"
            )
            for i, t in enumerate(txns[:5], 1):
                typ = t.get('type','')
                amt = float(t.get('amount', 0))
                rem = (t.get('remarks','') or '')[:20]
                arrow = '⬆️' if typ == 'DEPOSIT' else '⬇️'
                sign = '+' if typ == 'DEPOSIT' else '-'
                msg += f"\n{i}. {arrow} {sign}₹{amt:,.2f}\n   {rem}\n"
            msg += f"\n{'─'*30}"
            return msg
        else:
            return f"❌ {data.get('message','Error fetching statement')}"
    except Exception as e:
        return "⚠️ Cannot reach banking system. Try again shortly."

# ── Session memory (simple) ──────────────────────────────────────────────────
sessions = {}

@app.route('/chat', methods=['POST'])
def chat():
    body = request.json
    user_id = body.get('sender', 'user1')
    message = body.get('message', '').strip()

    if not message:
        return jsonify([{'text': 'Please type something!'}])

    # Session memory
    if user_id not in sessions:
        sessions[user_id] = {}
    session = sessions[user_id]

    # Extract account number if present
    acc = extract_account(message)
    if acc:
        session['account_number'] = acc

    intent = detect_intent(message)

    # Handle balance intent
    if intent == 'balance':
        account = acc or session.get('account_number')
        if account:
            reply = get_balance(account)
        else:
            reply = (
                "Please provide your account number 🔍\n\n"
                "Example: *balance CBI001001*\n\n"
                "_(Demo accounts: CBI001001, CBI001002, CBI001003)_"
            )
        return jsonify([{'text': reply}])

    # Handle statement intent
    if intent == 'statement':
        account = acc or session.get('account_number')
        if account:
            reply = get_statement(account)
        else:
            reply = (
                "Which account number? 📋\n\n"
                "Example: *statement CBI001001*"
            )
        return jsonify([{'text': reply}])

    # All other intents
    reply = RESPONSES.get(intent, RESPONSES['fallback'])
    return jsonify([{'text': reply}])

@app.route('/', methods=['GET'])
def health():
    return jsonify({'status': 'CENT Chatbot running', 'version': '1.0'})

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5005))
    app.run(host='0.0.0.0', port=port, debug=False)