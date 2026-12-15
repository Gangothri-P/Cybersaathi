from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "cybersaathi-secret-key-change-later"
app.config["UPLOAD_FOLDER"] = "uploads"
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

DB = "cybersaathi.db"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS quiz_scores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    score INTEGER,
                    total INTEGER,
                    language TEXT,
                    created_at TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    rating INTEGER,
                    comment TEXT,
                    created_at TEXT)''')
    conn.commit()
    conn.close()

init_db()

# ---------- Simple multilingual dictionary ----------
TEXTS = {
    "en": {
        "title": "CyberSaathi",
        "home": "Home",
        "checker": "Checker",
        "simulator": "Simulator",
        "emergency": "Emergency",
        "learn": "Learn",
        "quiz": "Quiz",
        "feedback": "Feedback",
        "analyze": "Analyse",
        "paste_placeholder": "Paste message, SMS, email or description here...",
        "upload_label": "Or upload screenshot / photo (optional)",
        "risk_low": "Low / No clear risk",
        "risk_medium": "Medium Risk",
        "risk_high": "High Risk – Likely Scam",
        "fact_check": "Fact-check & Official Links",
    },
    "kn": {
        "title": "ಸೈಬರ್ ಸಾಥಿ",
        "home": "ಮುಖಪುಟ",
        "checker": "ಪರಿಶೀಲಕ",
        "simulator": "ಸಿಮ್ಯುಲೇಟರ್",
        "emergency": "ತುರ್ತು",
        "learn": "ಕಲಿಯಿರಿ",
        "quiz": "ಕ್ವಿಜ್",
        "feedback": "ಪ್ರತಿಕ್ರಿಯೆ",
        "analyze": "ವಿಶ್ಲೇಷಿಸಿ",
        "paste_placeholder": "ಸಂದೇಶ, SMS, ಇಮೇಲ್ ಅಥವಾ ವಿವರವನ್ನು ಇಲ್ಲಿ ಅಂಟಿಸಿ...",
        "upload_label": "ಅಥವಾ ಸ್ಕ್ರೀನ್‌ಶಾಟ್ / ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ (ಐಚ್ಛಿಕ)",
        "risk_low": "ಕಡಿಮೆ ಅಪಾಯ",
        "risk_medium": "ಮಧ್ಯಮ ಅಪಾಯ",
        "risk_high": "ಹೆಚ್ಚು ಅಪಾಯ – ಸ್ಕ್ಯಾಮ್ ಸಾಧ್ಯತೆ",
        "fact_check": "ಅಧಿಕೃತ ಲಿಂಕ್‌ಗಳು ಮತ್ತು ಪರಿಶೀಲನೆ",
    }
}

def get_lang():
    return session.get("lang", "en")

def t(key):
    return TEXTS.get(get_lang(), TEXTS["en"]).get(key, key)

@app.context_processor
def inject_lang():
    return dict(t=t, lang=get_lang())

@app.route("/set_lang/<lang>")
def set_lang(lang):
    if lang in ["en", "kn"]:
        session["lang"] = lang
    return redirect(request.referrer or url_for("index"))

# ---------- Home ----------
@app.route("/")
def index():
    return render_template("index.html")

# ---------- Module A: Checker (with upload + URLs) ----------
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/checker", methods=["GET", "POST"])
def checker():
    result = None
    if request.method == "POST":
        text = request.form.get("content", "").strip().lower()
        url = request.form.get("url", "").strip()

        # Handle optional image upload (we only note it for prototype)
        file = request.files.get("screenshot")
        uploaded = False
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
            uploaded = True

        result = analyze_content(text, url, uploaded)
    return render_template("checker.html", result=result)

def analyze_content(text, url="", uploaded=False):
    flags = []
    score = 0

    phishing = ["verify your account", "click here", "urgent", "otp", "password",
                "account will be blocked", "suspended", "unusual activity", "login now"]
    arrest = ["digital arrest", "police", "cyber cell", "warrant", "video call",
              "court order", "fine immediately", "arrest warrant"]
    app_kw = ["download apk", "install from link", "unknown sources", "accessibility",
              "screen share", "remote access"]

    for k in phishing:
        if k in text:
            flags.append(f"Phishing indicator: “{k}”")
            score += 2
    for k in arrest:
        if k in text:
            flags.append(f"Digital arrest / impersonation: “{k}”")
            score += 3
    for k in app_kw:
        if k in text:
            flags.append(f"Malicious app indicator: “{k}”")
            score += 2

    if any(w in text for w in ["immediately", "within 24 hours", "last warning", "urgent action"]):
        flags.append("Strong urgency / fear language")
        score += 1

    if uploaded:
        flags.append("Screenshot uploaded – always verify independently")

    if score == 0:
        level, color, msg = "Low / No clear risk", "green", "No strong scam indicators found. Still never share OTP or passwords."
    elif score <= 3:
        level, color, msg = "Medium Risk", "orange", "Warning signs present. Do not click links or share personal information."
    else:
        level, color, msg = "High Risk – Likely Scam", "red", "Multiple strong indicators. Do not engage. Report if needed."

    # Always provide fact-check / official URLs
    official_links = [
        {"name": "National Cybercrime Reporting Portal", "url": "https://cybercrime.gov.in"},
        {"name": "Report on Helpline 1930", "url": "https://cybercrime.gov.in"},
        {"name": "CERT-In Advisories", "url": "https://www.cert-in.org.in"},
        {"name": "Sanchar Saathi / Chakshu", "url": "https://sancharsaathi.gov.in"},
    ]

    return {
        "level": level,
        "color": color,
        "message": msg,
        "flags": flags,
        "links": official_links,
        "user_url": url
    }

# ---------- Module B ----------
@app.route("/simulator")
def simulator():
    return render_template("simulator.html")

# ---------- Module C ----------
@app.route("/emergency")
def emergency():
    return render_template("emergency.html")

# ---------- Module D: Learning ----------
@app.route("/learning")
def learning():
    return render_template("learning.html")

# ---------- Quiz (fully working) ----------
@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    if request.method == "POST":
        answers = request.form
        correct = {"q1": "b", "q2": "a", "q3": "c", "q4": "b", "q5": "a"}
        score = sum(1 for q, ans in correct.items() if answers.get(q) == ans)

        conn = get_db()
        conn.execute("INSERT INTO quiz_scores (score, total, language, created_at) VALUES (?, ?, ?, ?)",
                     (score, 5, get_lang(), datetime.now().isoformat()))
        conn.commit()
        conn.close()

        return render_template("quiz.html", score=score, total=5, submitted=True)

    return render_template("quiz.html", submitted=False)

# ---------- Feedback form ----------
@app.route("/feedback", methods=["GET", "POST"])
def feedback():
    if request.method == "POST":
        name = request.form.get("name", "Anonymous")
        rating = int(request.form.get("rating", 3))
        comment = request.form.get("comment", "")

        conn = get_db()
        conn.execute("INSERT INTO feedback (name, rating, comment, created_at) VALUES (?, ?, ?, ?)",
                     (name, rating, comment, datetime.now().isoformat()))
        conn.commit()
        conn.close()
        flash("Thank you for your feedback!")
        return redirect(url_for("feedback"))

    return render_template("feedback.html")

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)