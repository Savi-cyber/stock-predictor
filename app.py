from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3, os, pickle, random
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "luxury_stock.db")
MODEL_CANDIDATES = ["stock_model.pkl", "model.pkl", "model.sav"]

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = "super_secret_key_change_me"

# ---------------- Model loading ----------------
model = None 
for mp in MODEL_CANDIDATES:
    p = os.path.join(BASE_DIR, mp)
    if os.path.exists(p):
        try:
            with open(p, "rb") as f:
                model = pickle.load(f)
            print(f"✅ Loaded model from {mp}")
            break
        except Exception as e:
            print(f"⚠️ Could not load {mp}: {e}")

# ---------------- DB ----------------
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = db()
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    );""")
    c.execute("""CREATE TABLE IF NOT EXISTS predictions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        company TEXT,
        ticker TEXT,
        open REAL, high REAL, low REAL, volume REAL,
        prediction REAL,
        created_at TEXT
    );""")
    conn.commit()
    conn.close()

init_db()

# ---------------- Routes ----------------
@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET","POST"])
def login():
    msg = None
    if request.method == "POST":
        u = request.form.get("username","").strip()
        p = request.form.get("password","")
        con = db(); cur = con.cursor()
        cur.execute("SELECT id, username FROM users WHERE username=? AND password=?", (u,p))
        row = cur.fetchone()
        con.close()
        if row:
            session["user_id"] = row["id"]
            session["username"] = row["username"]
            return redirect(url_for("dashboard"))
        msg = "Invalid username or password."
    return render_template("login.html", error=msg)

@app.route("/register", methods=["GET","POST"])
def register():
    msg = None
    if request.method == "POST":
        u = request.form.get("username","").strip()
        p = request.form.get("password","")
        if not u or not p:
            msg = "Please fill both fields."
            return render_template("register.html", error=msg)
        try:
            con = db(); cur = con.cursor()
            cur.execute("INSERT INTO users(username,password) VALUES(?,?)", (u,p))
            con.commit(); con.close()
            return redirect(url_for("login"))
        except Exception as e:
            msg = "Username already exists."
    return render_template("register.html", error=msg)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session: return redirect(url_for("login"))
    return render_template("dashboard.html", username=session["username"])

@app.route("/history")
def history():
    if "user_id" not in session: return redirect(url_for("login"))
    con = db(); cur = con.cursor()
    cur.execute("SELECT * FROM predictions WHERE user_id=? ORDER BY id DESC LIMIT 200", (session["user_id"],))
    rows = cur.fetchall()
    con.close()
    return render_template("history.html", rows=rows)

# --------------- API -----------------
@app.route("/predict", methods=["POST"])
def predict():
    if "user_id" not in session:
        return jsonify({"error":"unauthorized"}), 401
    data = request.get_json(force=True)
    company = (data.get("company") or "").strip()
    ticker = (data.get("ticker") or "").strip().upper()
    try:
        open_p = float(data.get("open",0))
        high   = float(data.get("high",0))
        low    = float(data.get("low",0))
        volume = float(data.get("volume",0))
    except Exception as e:
        return jsonify({"error":"bad_input","detail":str(e)}), 400

    # model or fallback
    if model:
        try:
            y = model.predict([[open_p, high, low, volume]])
            pred = float(y[0])
        except Exception:
            pred = (open_p + high + low)/3 + random.uniform(-1.2,1.2)
    else:
        pred = (open_p + high + low)/3 + random.uniform(-1.2,1.2)
    pred = round(pred, 2)

    # mini series for chart
    chart_labels = ["T-3", "T-2", "T-1", "Now", "Prediction"]
    chart_prices = [
        round(open_p - 1.8,2),
        round(open_p - 0.7,2),
        round(open_p + 0.4,2),
        round(open_p,2),
        pred
    ]

    # save history
    try:
        con = db(); cur = con.cursor()
        cur.execute("""INSERT INTO predictions(user_id, company, ticker, open, high, low, volume, prediction, created_at)
                       VALUES(?,?,?,?,?,?,?,?,?)""",
                    (session["user_id"], company, ticker, open_p, high, low, volume, pred, datetime.utcnow().isoformat()))
        con.commit(); con.close()
    except Exception as e:
        # don't fail UI if history insert fails
        pass

    return jsonify({
        "company": company,
        "ticker": ticker,
        "prediction": pred,
        "chart_labels": chart_labels,
        "chart_prices": chart_prices
    })

if __name__ == "__main__":
    app.run(debug=True)
