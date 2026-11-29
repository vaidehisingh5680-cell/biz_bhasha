"""BhashaBiz demo backend (FastAPI + SQLite).
Rule-based intent parser (dev-mode adapter, no API keys needed).
The parser never touches the DB: parse -> validate -> confirm -> execute via fixed code paths.

Run:  cd backend  ->  python -m uvicorn main:app --reload
Open: http://127.0.0.1:8000   (this server also serves index.html, style.css, script.js)
"""
import os, sqlite3, re, uuid, datetime as dt
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

BASE = Path(__file__).resolve().parent
DB = os.getenv("DB_PATH", str(BASE / "bhashabiz.db"))
FRONT_DIRS = [BASE.parent / "frontend", BASE.parent]          # index.html in ../frontend or repo root
FRONT_FILES = {"index.html", "style.css", "script.js"}

app = FastAPI(title="BhashaBiz")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.getenv("ALLOWED_ORIGINS", "*").split(",")],
    allow_methods=["*"], allow_headers=["*"],
)

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://YOUR-VERCEL-DOMAIN.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def db():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row; return c

def init():
    c = db()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY, name TEXT UNIQUE, phone TEXT, balance REAL DEFAULT 0);
    CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY, name TEXT UNIQUE, unit TEXT, qty REAL, price REAL, min_stock REAL);
    CREATE TABLE IF NOT EXISTS transactions(id INTEGER PRIMARY KEY, customer TEXT, type TEXT, product TEXT, qty REAL, amount REAL, voice_text TEXT, created_at TEXT);
    CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, customer TEXT, body TEXT, status TEXT, created_at TEXT);
    CREATE TABLE IF NOT EXISTS voice_logs(id INTEGER PRIMARY KEY, text TEXT, parsed TEXT, created_at TEXT);
    """)
    if not c.execute("SELECT 1 FROM customers").fetchone():
        c.executemany("INSERT INTO customers(name,phone,balance) VALUES(?,?,?)",
            [("Ramesh","+919800000001",200),("Suresh","+919800000002",0),
             ("Priya","+919800000003",450),("Anjali","+919800000004",0)])
        c.executemany("INSERT INTO products(name,unit,qty,price,min_stock) VALUES(?,?,?,?,?)",
            [("Rice","kg",50,70,10),("Wheat flour","kg",40,45,10),("Milk","litre",20,56,5),
             ("Sugar","kg",30,45,8),("Cooking oil","litre",15,150,5),("Biscuits","packet",12,10,10)])
    c.commit(); c.close()
init()

# ---------- parsing ----------
NUM = {"ek":1,"do":2,"teen":3,"char":4,"chaar":4,"paanch":5,"panch":5,"chhe":6,"chah":6,"saat":7,"aath":8,"nau":9,"das":10,
       "bees":20,"tees":30,"chaalis":40,"chalis":40,"pachas":50,"saath":60,"sattar":70,"assi":80,"nabbe":90,
       "one":1,"two":2,"three":3,"four":4,"five":5,"ten":10,"twenty":20,"fifty":50}
UNITS = {"kilo":"kg","kg":"kg","litre":"litre","liter":"litre","packet":"packet","packets":"packet"}
CUR = {"rupaye","rupay","rupaya","rupees","rupee","rs","₹"}
PROD = {"chawal":"Rice","rice":"Rice","atta":"Wheat flour","aata":"Wheat flour","flour":"Wheat flour",
        "doodh":"Milk","milk":"Milk","cheeni":"Sugar","sugar":"Sugar","tel":"Cooking oil","oil":"Cooking oil",
        "biscuit":"Biscuits","biscuits":"Biscuits"}

def numbers(tk):
    out, i = [], 0
    isnum = lambda t: re.fullmatch(r"\d+(\.\d+)?", t) is not None
    while i < len(tk):
        if isnum(tk[i]) or tk[i] in NUM or tk[i] in ("sau","hundred","hazaar","thousand"):
            cur = tot = 0; j = i
            while j < len(tk):
                t = tk[j]
                if isnum(t): cur += float(t)
                elif t in NUM: cur += NUM[t]
                elif t in ("sau","hundred"): cur = (cur or 1) * 100
                elif t in ("hazaar","thousand"): tot += (cur or 1) * 1000; cur = 0
                else: break
                j += 1
            out.append((tot + cur, i, j)); i = j
        else: i += 1
    return out

def parse(text, customers):
    tk = re.findall(r"\d+(?:\.\d+)?|[^\W\d_]+|₹", text.lower())
    p = {"intent": None, "customer": None, "product": None, "quantity": None, "unit": None, "amount": None}
    for n, s, e in numbers(tk):
        nxt = tk[e] if e < len(tk) else ""; prv = tk[s-1] if s else ""
        if nxt in UNITS and p["quantity"] is None: p["quantity"], p["unit"] = n, UNITS[nxt]
        elif (nxt in CUR or prv in CUR) and p["amount"] is None: p["amount"] = n
    for t in tk:
        if t in PROD: p["product"] = PROD[t]
    for name in customers:
        if name.lower() in tk: p["customer"] = name
    if not p["customer"]:
        m = re.search(r"\b([A-Z][a-z]+)\s+(?:ko|ka|ke)\b", text)
        if m and m.group(1).lower() not in PROD: p["customer"] = m.group(1)
    has = lambda *w: any(x in tk for x in w)
    if has("reminder","yaad"): p["intent"] = "reminder"
    elif has("stock","bacha","bachi"): p["intent"] = "stock"
    elif has("baaki","balance","bakaya") or ("kitna" in tk and has("udhaar","udhar")): p["intent"] = "balance"
    elif has("udhaar","udhar","credit","khata"): p["intent"] = "credit"
    elif has("payment","paid","wapas","received","mile","diye") and p["amount"]: p["intent"] = "payment"
    elif has("becha","bech","sale","sold","cash"): p["intent"] = "sale"
    return p

# ---------- helpers ----------
def T(lang, hi, en): return hi if lang == "hi" else en
PENDING = {}

class Cmd(BaseModel):
    text: str
    lang: str = "hi"

class Confirm(BaseModel):
    id: str
    lang: str = "hi"

# ---------- routes ----------
@app.get("/health")
def health(): return {"ok": True}

@app.post("/api/reset")
def reset():
    c = db()
    c.executescript("DROP TABLE IF EXISTS customers; DROP TABLE IF EXISTS products; "
                    "DROP TABLE IF EXISTS transactions; DROP TABLE IF EXISTS messages; "
                    "DROP TABLE IF EXISTS voice_logs;")
    c.close(); PENDING.clear(); init()
    return {"ok": True}

@app.post("/api/voice/process")
def process(cmd: Cmd):
    c = db(); L = cmd.lang
    names = [r["name"] for r in c.execute("SELECT name FROM customers")]
    p = parse(cmd.text, names)
    c.execute("INSERT INTO voice_logs(text,parsed,created_at) VALUES(?,?,?)",
              (cmd.text, str(p), dt.datetime.now().isoformat())); c.commit()
    it, who = p["intent"], p["customer"]
    if not it:
        return {"status": "ask", "message": T(L, "Maaf kijiye, samajh nahi aaya. Dobara bolein.", "Sorry, I didn't understand. Please try again."), "parsed": p}
    if it in ("credit", "payment", "balance", "reminder") and not who:
        return {"status": "ask", "message": T(L, "Kis customer ke liye?", "Which customer?"), "parsed": p}
    if it == "balance":
        r = c.execute("SELECT balance FROM customers WHERE name=?", (who,)).fetchone()
        if not r: return {"status": "ask", "message": T(L, f"{who} khata mein nahi mila.", f"{who} not found."), "parsed": p}
        return {"status": "answer", "message": T(L, f"{who} ka ₹{r['balance']:.0f} udhaar baaki hai.", f"{who} owes ₹{r['balance']:.0f}."), "parsed": p}
    if it == "stock":
        if not p["product"]: return {"status": "ask", "message": T(L, "Kaunsa saamaan?", "Which product?"), "parsed": p}
        r = c.execute("SELECT qty,unit FROM products WHERE name=?", (p["product"],)).fetchone()
        if not r: return {"status": "ask", "message": T(L, f"{p['product']} stock mein nahi hai.", f"{p['product']} not found."), "parsed": p}
        return {"status": "answer", "message": T(L, f"{p['product']} ka {r['qty']:g} {r['unit']} stock bacha hai.", f"{r['qty']:g} {r['unit']} of {p['product']} left."), "parsed": p}
    if it in ("credit", "payment", "sale") and not p["amount"]:
        return {"status": "ask", "message": T(L, "Kitne rupaye? (main khud amount nahi banata)", "What amount in rupees? (I never guess amounts)"), "parsed": p}
    if it == "reminder":
        r = c.execute("SELECT balance FROM customers WHERE name=?", (who,)).fetchone()
        if not r or r["balance"] <= 0:
            return {"status": "answer", "message": T(L, f"{who} ka koi udhaar baaki nahi hai.", f"{who} has no pending balance."), "parsed": p}
        p["amount"] = r["balance"]
        recent = c.execute("SELECT 1 FROM messages WHERE customer=? AND created_at>?",
                           (who, (dt.datetime.now() - dt.timedelta(hours=1)).isoformat())).fetchone()
        if recent:
            return {"status": "answer", "message": T(L, "Abhi hi reminder bheja ja chuka hai.", "A reminder was just sent."), "parsed": p}
    pid = str(uuid.uuid4()); PENDING[pid] = p
    msg = {"credit": T(L, f"Samajh gaya! {who} ke naam ₹{p['amount']:.0f} ka udhaar add kar doon?", f"Add ₹{p['amount']:.0f} credit for {who}?"),
           "payment": T(L, f"{who} se ₹{p['amount']:.0f} ka payment record karoon?", f"Record ₹{p['amount']:.0f} payment from {who}?"),
           "sale": T(L, f"₹{p['amount']:.0f} ki cash sale record karoon?", f"Record a ₹{p['amount']:.0f} cash sale?"),
           "reminder": T(L, f"{who} ko ₹{p['amount']:.0f} ka reminder WhatsApp par bhejoon?", f"Send ₹{p['amount']:.0f} reminder to {who}?")}[it]
    return {"status": "confirm", "message": msg, "pending_id": pid, "parsed": p}

@app.post("/api/voice/confirm")
def confirm(cf: Confirm):
    p = PENDING.pop(cf.id, None)   # pop = idempotent: a double-click cannot commit twice
    if not p: raise HTTPException(404, "Already processed or expired")
    c = db(); L = cf.lang; now = dt.datetime.now().isoformat(); who, amt = p["customer"], p["amount"]
    try:
        if who and not c.execute("SELECT 1 FROM customers WHERE name=?", (who,)).fetchone():
            c.execute("INSERT INTO customers(name) VALUES(?)", (who,))
        if p["intent"] == "reminder":
            body = f"Namaste {who} ji! Aapka ₹{amt:.0f} ka payment abhi pending hai. Kripya suvidha anusar payment kar dein. Dhanyavaad!"
            c.execute("INSERT INTO messages(customer,body,status,created_at) VALUES(?,?,?,?)",
                      (who, body, "delivered (simulated)", now))
            c.commit()
            return {"status": "done", "message": T(L, "Reminder bhej diya gaya (simulated WhatsApp).", "Reminder sent (simulated WhatsApp).")}
        if p["intent"] == "credit":
            c.execute("UPDATE customers SET balance=balance+? WHERE name=?", (amt, who))
        if p["intent"] == "payment":
            c.execute("UPDATE customers SET balance=MAX(balance-?,0) WHERE name=?", (amt, who))
        if p["intent"] in ("credit", "sale") and p["product"] and p["quantity"]:
            cur = c.execute("UPDATE products SET qty=qty-? WHERE name=? AND qty>=?",
                            (p["quantity"], p["product"], p["quantity"]))
            if cur.rowcount == 0: raise ValueError("Insufficient stock")
        c.execute("INSERT INTO transactions(customer,type,product,qty,amount,voice_text,created_at) VALUES(?,?,?,?,?,?,?)",
                  (who, p["intent"], p["product"], p["quantity"], amt, "", now))
        c.commit()
    except Exception as e:
        c.rollback(); raise HTTPException(400, str(e))
    msg = T(L, "Ho gaya!", "Done!")
    if who:
        b = c.execute("SELECT balance FROM customers WHERE name=?", (who,)).fetchone()["balance"]
        msg += T(L, f" {who} ka total baaki udhaar ₹{b:.0f} hai.", f" {who}'s total balance is ₹{b:.0f}.")
    return {"status": "done", "message": msg}

@app.get("/api/summary")
def summary():
    c = db(); today = dt.date.today().isoformat()
    rows = lambda q, *a: [dict(r) for r in c.execute(q, a)]
    return {
        "today_sales": c.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE type IN('sale','credit') AND created_at>=?", (today,)).fetchone()[0],
        "outstanding": c.execute("SELECT COALESCE(SUM(balance),0) FROM customers").fetchone()[0],
        "customers": rows("SELECT * FROM customers ORDER BY balance DESC"),
        "products": rows("SELECT * FROM products"),
        "transactions": rows("SELECT * FROM transactions ORDER BY id DESC LIMIT 200"),
        "messages": rows("SELECT * FROM messages ORDER BY id DESC LIMIT 8"),
    }

# ---------- serve the frontend from this same server (no CORS / file:// problems) ----------
def _front(name):
    for d in FRONT_DIRS:
        f = d / name
        if f.is_file(): return f
    return None

@app.get("/", include_in_schema=False)
def index():
    f = _front("index.html")
    if not f: raise HTTPException(404, "index.html not found (keep it in the repo root or ../frontend)")
    return FileResponse(f)

@app.get("/{filename}", include_in_schema=False)
def static_file(filename: str):
    f = _front(filename) if filename in FRONT_FILES else None
    if not f: raise HTTPException(404, "Not found")
    return FileResponse(f)
