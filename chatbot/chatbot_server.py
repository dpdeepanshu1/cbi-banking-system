from flask import Flask, request, jsonify
from flask_cors import CORS
import requests, re, os
from datetime import datetime

app = Flask(__name__)
CORS(app)

BANKING_API = os.environ.get("BANKING_API", "https://cbi-banking-system.onrender.com")

INTENTS = {
    'balance':       [r'balance',r'kitna paisa',r'how much',r'paisa kitna',r'check balance',r'balance batao',r'balance enquiry',r'account balance'],
    'statement':     [r'statement',r'transaction',r'history',r'recent',r'mini statement',r'transactions dikhao',r'last \d+'],
    'loan':          [r'loan',r'home loan',r'personal loan',r'mudra',r'kcc',r'kishan',r'education loan',r'vehicle loan',r'qarz',r'cent neo'],
    'interest':      [r'interest',r'fd rate',r'byaj',r'rate of interest',r'fd interest',r'savings rate'],
    'transfer':      [r'transfer',r'send money',r'neft',r'rtgs',r'imps',r'fund transfer',r'paisa bhejo'],
    'upi':           [r'upi',r'bhim',r'cent upi',r'qr code',r'upi id',r'upi payment'],
    'account_open':  [r'open account',r'new account',r'account kholna',r'account open',r'create account'],
    'block_card':    [r'block card',r'card lost',r'card stolen',r'hotlist',r'card kho',r'card band',r'lost card'],
    'atm':           [r'atm',r'cash machine',r'nearest atm',r'atm location',r'atm near',r'atm kahan',r'where is atm',r'find atm'],
    'greet':         [r'^hi$',r'^hello$',r'^hey$',r'namaste',r'^help$',r'^start$',r'good morning',r'good afternoon',r'helo'],
    'bye':           [r'^bye$',r'^goodbye$',r'thank you',r'thanks',r'^exit$',r'shukriya',r'that.?s all'],
    'cent_neo':      [r'cent neo',r'digital loan',r'online loan',r'instant loan'],
    'cent_eez':      [r'cent eez',r'centeez',r'omni',r'new app'],
    'cent_bot':      [r'cent bot',r'chatbot',r'bot',r'virtual assistant',r'ai assistant'],
    'languages':     [r'language',r'hindi',r'regional',r'bhasha',r'marathi',r'tamil',r'telugu'],
    'fd':            [r'fixed deposit',r'fd open',r'book fd',r'open fd',r'fd account'],
    'rupay':         [r'rupay',r'debit card',r'card',r'platinum card',r'soundbox'],
    'nps':           [r'nps',r'pension',r'national pension',r'retirement'],
    'sukanya':       [r'sukanya',r'girl child',r'beti',r'samridhi'],
}

RESPONSES = {
    'greet': """🏦 *Namaste! I am CENT*
_Central Electronic Navigation Tool_
Your 24x7 CBI Virtual Assistant

I can help you with:
💰 Balance & Mini Statement
🏠 Loans — Home, Personal, MUDRA, KCC
📊 Interest Rates & FD Booking
💸 Fund Transfer — NEFT/RTGS/UPI
🏧 ATM & Branch Locator
📱 Cent Mobile, Cent eeZ App Help
🔴 Card Block & Emergency Help

_Type your question in English or Hindi_ 👇""",

    'loan': """🏠 *CBI Loan Products:*

- *Home Loan* — from 8.50% p.a., up to 30 yrs
- *Personal Loan* — up to ₹10L, instant disbursal
- *Digital MUDRA* — up to ₹10L via Cent NEO ✨
- *Kishan Credit Card* — farmers via Cent NEO ✨
- *Education Loan* — up to ₹20 lakhs
- *Vehicle Loan* — new & used vehicles
- *Gold Loan* — digital, no branch visit

🏆 *Cent NEO* won SKOCH Gold Award 2024!
Apply at centralbank.bank.in/cent-neo

Want EMI calculation help?""",

    'interest': """💰 *Current Interest Rates:*

*Savings & Deposits:*
- Savings Account: 4.00% p.a.
- FD 1-2 years: 6.75% p.a.
- FD 2-3 years: 7.00% p.a.
- Senior Citizen: +0.50% extra

*Loans:*
- Home Loan: 8.50% p.a. onwards
- Personal Loan: 11.00% p.a. onwards
- MUDRA Loan: 10.00% p.a. onwards

⚠️ Visit centralbank.bank.in for latest rates""",

    'transfer': """💸 *Fund Transfer Options:*

- *NEFT* — 24x7, any amount, ~30 min
- *RTGS* — ₹2L+, real-time, 24x7
- *IMPS* — Instant, any amount, 24x7
- *UPI* — Instant via BHIM Cent UPI

✅ NEFT/RTGS via internet banking = FREE
✅ 140+ functionalities on internet banking

Use *Cent eeZ* or *Cent Mobile* for transfers!""",

    'upi': """📱 *BHIM Cent UPI:*

1. Download *Cent Mobile* or *Cent eeZ* app
2. Register with CBI account number
3. Create UPI ID (yourname@cbi)
4. Send & receive instantly!

✅ Zero charges | 24x7 | Up to ₹1L/txn
✅ QR code payments at shops
✅ Rewards points on first 5 transactions!

Soundbox with QR also available at branches 🔊""",

    'account_open': """📝 *Open CBI Account:*

*Online via Cent eeZ / Cent Mobile:*
1. Download app
2. Click Open Account
3. Video KYC — instant!

*At Branch:*
- Aadhaar + PAN card
- Passport photo
- Min ₹500 deposit (Savings)

*Available in 10 regional languages!*
Hindi, Marathi, Punjabi, Gujarati, Tamil,
Telugu, Malayalam, Kannada, Bengali, Odia

Want me to create a demo account now?""",

    'block_card': """🔴 *Block Card IMMEDIATELY:*

1. *SMS:* LOST to 917738002672
   Or: LOST<space>card number
2. *Toll-free:* 1800-22-1911
3. *Cent eeZ / Cent Mobile:* Settings→Card→Block
4. *Internet Banking:* Cards→Hotlist

⚠️ Also report fraud at cybercrime.gov.in
📞 CBI Contact: 160 001 4040 (Transactional)

Stay safe! Reporting loss or fraud?""",

    'atm': """🏧 *Find Nearest CBI ATM/Branch:*

*Quick ways:*
1. *Cent eeZ App* → ATM/Branch Locator 📍
2. *Google Maps* → Search "Central Bank of India ATM near me"
3. *Website:* centralbank.bank.in → Branch/ATM
4. *Call:* 1800-22-1911

*CBI ATM Facts:*
✅ 4500+ ATMs across India
✅ Rupay Platinum — Daily limit ₹2 lakhs
✅ YONO Cash style cardless withdrawal coming

*Card Lost at ATM?*
SMS LOST to 917738002672 immediately!""",

    'cent_neo': """🚀 *Cent NEO — AI Digital Lending:*

✅ Zero branch visit
✅ Instant approval (minutes!)
✅ AI + ML credit assessment
✅ Digital KYC

*Products:*
- Digital MUDRA Loan
- Kishan Credit Card (KCC)
- Pre-approved Personal Loans
- Gold Loan — fully digital

🏆 *SKOCH Gold Award 2024 Winner!*
🏆 Best Technology Bank 2025

Apply: centralbank.bank.in/cent-neo""",

    'cent_eez': """📱 *Cent eeZ — New Omni-Channel App:*

CBI's latest all-in-one banking app!

✅ Banking + Investment + Shopping + Insurance
✅ One app for everything
✅ Available Android & iOS
✅ 24x7 access

*Features:*
- Account management
- Fund transfers
- Loan applications
- Bill payments
- Investment products

Download: Search "Cent eeZ" on Play Store / App Store""",

    'cent_bot': """🤖 *About Cent Bot:*

Cent Bot is CBI's official AI chatbot on the Cent Mobile login page. It answers customer queries automatically using AI.

*I am CENT* — a demo version built on similar technology showing how CBI's digital assistant works.

*Real CBI support:*
📞 1800-22-1911 (Toll-free)
🌐 centralbank.bank.in
📱 Cent eeZ / Cent Mobile app""",

    'languages': """🌐 *CBI supports 11 languages:*

English + Hindi + 9 Regional:
- Marathi • Punjabi • Gujarati
- Tamil • Telugu • Malayalam
- Kannada • Bengali • Odia • Assamese

Available on:
✅ Internet Banking (11 languages, 45 services, 140+ functions)
✅ Cent Mobile app
✅ Website (powered by BHASHINI AI 🇮🇳)""",

    'fd': """💳 *Fixed Deposit (FD) at CBI:*

*Tenure:* 7 days to 10 years
*Interest:* 5.50% to 7.25% p.a.
*Senior Citizen:* Extra 0.50%

*Cent Suraksha Deposit* — special senior scheme

*How to open FD:*
1. Cent eeZ / Cent Mobile app → FD
2. Internet Banking → Deposits → FD
3. Visit nearest branch

*Premature withdrawal:* Allowed with penalty
*Nomination:* Available""",

    'rupay': """💳 *CBI Debit Cards:*

*Rupay Platinum:*
✅ Daily limit ₹2 lakhs
✅ International + Domestic
✅ Wellness benefits

*Rewards:*
🎁 Points on shopping via Debit Card
🎁 Points on Cent Mobile / BHIM Cent UPI
🎁 First 5 transactions after new onboarding

*Block Lost Card:*
SMS LOST to 917738002672""",

    'nps': """🏦 *National Pension System (NPS):*

CBI offers NPS — voluntary defined contribution pension.

✅ Tax benefits under Section 80C
✅ Market-linked returns
✅ Flexible contribution
✅ Available at all CBI branches

*How to join:*
Visit nearest branch or apply online
at enps.nsdl.com with CBI as PoP""",

    'sukanya': """👧 *Sukanya Samriddhi Yojana (SSY):*

Government scheme exclusively for girl child!

✅ Interest: ~8.20% p.a. (highest small savings)
✅ Tax free returns
✅ Deposit: Min ₹250, Max ₹1.5L/year
✅ Maturity: 21 years from opening

*Eligibility:* Girl child below 10 years

Open at any CBI branch with:
- Birth certificate of girl child
- Parent/guardian Aadhaar + PAN""",

    'bye': """🙏 *Thank you for banking with CBI!*

_Central Bank of India — Central To You Since 1911_

*24x7 Support:*
📞 1800-22-1911 (Toll-free)
📞 160 001 4040 (Transactional)
🌐 centralbank.bank.in
📱 Cent eeZ | Cent Mobile

Have a wonderful day! — CENT 🏦""",

    'fallback': """I didn't quite understand that. 🤔

Try asking:
- *"balance CBI001001"* — Check balance
- *"statement CBI001001"* — Mini statement
- *"loan information"* — Loan products
- *"nearest ATM"* — ATM locator
- *"interest rates"* — Current rates
- *"block my card"* — Emergency card block

📞 Helpline: *1800-22-1911* (24x7 Toll-free)"""
}

def extract_account(text):
    patterns = [r'CBI\d{4,}', r'cbi\d{4,}', r'\b\d{10,}\b']
    for p in patterns:
        m = re.search(p, text, re.IGNORECASE)
        if m:
            return m.group().upper()
    return None

def detect_intent(text):
    text_lower = text.lower().strip()
    scores = {}
    for intent, patterns in INTENTS.items():
        score = sum(1 for p in patterns if re.search(p, text_lower))
        if score > 0:
            scores[intent] = score
    return max(scores, key=scores.get) if scores else 'fallback'

def format_amount(amount):
    try:
        return f"₹{float(amount):,.2f}"
    except:
        return f"₹{amount}"

def get_balance(account_number):
    try:
        r = requests.get(f"{BANKING_API}/api/accounts/{account_number}/balance", timeout=10)
        data = r.json()
        if data.get('success'):
            d = data['data']
            return (
                f"✅ *Balance Enquiry*\n\n"
                f"👤 {d.get('accountHolder')}\n"
                f"🏦 Account: {d.get('accountNumber')}\n"
                f"💰 Balance: *{format_amount(d.get('balance',0))}*\n\n"
                f"_Live from CBI Banking System_\n"
                f"Want to see recent transactions?"
            )
        return f"❌ {data.get('message','Account not found')}\n\nDemo: CBI001001, CBI001002, CBI001003"
    except:
        return "⚠️ Banking system temporarily unavailable.\nCall 1800-22-1911 for balance."

def get_statement(account_number):
    try:
        r = requests.get(f"{BANKING_API}/api/reports/statement/{account_number}", timeout=10)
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
                    f"💰 Balance: {format_amount(balance)}\n\n"
                    f"No transactions yet.\nMake a deposit to get started!"
                )
            msg = (
                f"📋 *Mini Statement*\n"
                f"👤 {holder}\n"
                f"💰 Balance: {format_amount(balance)}\n"
                f"{'─'*28}\n"
            )
            for i, t in enumerate(txns[:5], 1):
                typ = t.get('type', '')
                amt = float(t.get('amount', 0))
                rem = (t.get('remarks') or '')[:22]
                arrow = '⬆️' if typ == 'DEPOSIT' else '⬇️'
                sign = '+' if typ == 'DEPOSIT' else '-'
                msg += f"\n{i}. {arrow} {sign}{format_amount(amt)}\n   {rem}\n"
            msg += f"\n{'─'*28}\n💡 Internet banking for full statement"
            return msg
        return f"❌ {data.get('message','Error fetching statement')}"
    except:
        return "⚠️ Cannot reach banking system. Try again shortly."

sessions = {}

@app.route('/chat', methods=['POST'])
def chat():
    body = request.json or {}
    user_id = body.get('sender', 'user1')
    message = body.get('message', '').strip()

    if not message:
        return jsonify([{'text': 'Please type something!'}])

    if user_id not in sessions:
        sessions[user_id] = {}
    session = sessions[user_id]

    acc = extract_account(message)
    if acc:
        session['account_number'] = acc

    intent = detect_intent(message)

    if intent == 'balance':
        account = acc or session.get('account_number')
        if account:
            return jsonify([{'text': get_balance(account)}])
        return jsonify([{'text': "Please provide account number 🔍\n\nExample: *balance CBI001001*\n\nDemo accounts: CBI001001, CBI001002, CBI001003"}])

    if intent == 'statement':
        account = acc or session.get('account_number')
        if account:
            return jsonify([{'text': get_statement(account)}])
        return jsonify([{'text': "Which account? 📋\n\nExample: *statement CBI001001*"}])

    reply = RESPONSES.get(intent, RESPONSES['fallback'])
    return jsonify([{'text': reply}])

@app.route('/welcome', methods=['GET'])
def welcome():
    return jsonify([{'text': RESPONSES['greet']}])

@app.route('/', methods=['GET'])
def health():
    return jsonify({'status': 'CENT Chatbot running', 'bank': 'Central Bank of India', 'version': '2.0'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5005))
    app.run(host='0.0.0.0', port=port, debug=False)