from flask import Flask, render_template, request, jsonify, session
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "change-this-to-any-random-string"

DB = "cybersaathi.db"

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS quiz_scores
                 (id INTEGER PRIMARY KEY, score INTEGER, total INTEGER, 
                  created_at TEXT)''')
    conn.commit()
    conn.close()

init_db()

# ---------- Home ----------
@app.route("/")
def index():
    return render_template("index.html")

# ---------- Module A: Checker ----------
@app.route("/checker", methods=["GET", "POST"])
def checker():
    result = None
    if request.method == "POST":
        text = request.form.get("content", "").lower().strip()
        result = analyze_content(text)
    return render_template("checker.html", result=result)

def analyze_content(text):
    """Very simple rule-based checker — easy to extend"""
    flags = []
    score = 0

    # Phishing indicators
    phishing_keywords = [
        "verify your account", "click here immediately", "urgent action required",
        "your account will be blocked", "otp", "password", "login now",
        "suspended", "unusual activity", "confirm your identity"
    ]
    for k in phishing_keywords:
        if k in text:
            flags.append(f"Phishing keyword detected: “{k}”")
            score += 2

    # Digital arrest indicators
    arrest_keywords = [
        "digital arrest", "police station", "cyber cell", "warrant",
        "arrest warrant", "video call", "court order", "legal action",
        "fine immediately", "payment to avoid arrest"
    ]
    for k in arrest_keywords:
        if k in text:
            flags.append(f"Digital arrest / impersonation keyword: “{k}”")
            score += 3

    # Malicious app indicators
    app_keywords = [
        "download this apk", "install from link", "enable unknown sources",
        "permissions", "accessibility service", "screen share", "remote access"
    ]
    for k in app_keywords:
        if k in text:
            flags.append(f"Suspicious app / permission language: “{k}”")
            score += 2

    # Urgency + fear
    if any(w in text for w in ["immediately", "urgent", "within 24 hours", "last warning"]):
        flags.append("Strong urgency / fear language detected")
        score += 1

    if score == 0:
        return {
            "level": "Low / No clear risk",
            "color": "green",
            "message": "No strong scam indicators found. Still be careful and never share OTP or passwords.",
            "flags": []
        }
    elif score <= 3:
        return {
            "level": "Medium Risk",
            "color": "orange",
            "message": "Several warning signs present. Do not click links or share any personal information.",
            "flags": flags
        }
    else:
        return {
            "level": "High Risk – Likely Scam",
            "color": "red",
            "message": "Multiple strong scam indicators. Do not engage. Report if needed.",
            "flags": flags
        }

# ---------- Module B: Simulator ----------
@app.route("/simulator")
def simulator():
    return render_template("simulator.html")

# ---------- Module C: Emergency ----------
@app.route("/emergency")
def emergency():
    return render_template("emergency.html")

# ---------- Module D: Learning + Quiz ----------
@app.route("/learning")
def learning():
    return render_template("learning.html")

@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    if request.method == "POST":
        answers = request.form
        score = 0
        # Simple scoring (you can expand the questions)
        correct = {
            "q1": "b",
            "q2": "a",
            "q3": "c",
            "q4": "b",
            "q5": "a"
        }
        for q, ans in correct.items():
            if answers.get(q) == ans:
                score += 1

        # Save to SQLite
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("INSERT INTO quiz_scores (score, total, created_at) VALUES (?, ?, ?)",
                  (score, 5, datetime.now().isoformat()))
        conn.commit()
        conn.close()

        return render_template("quiz.html", score=score, total=5, submitted=True)

    return render_template("quiz.html", submitted=False)

if __name__ == "__main__":
    app.run(debug=True)