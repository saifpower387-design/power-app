from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3

app = Flask(__name__)
app.secret_key = "power_secret_2025"

DB_NAME = "power.db"


def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT,
                details TEXT,
                anonymous TEXT
            )
        """)
        conn.commit()


init_db()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/submit", methods=["POST"])
def submit():
    type_request = request.form.get("type")
    details = request.form.get("details")
    anonymous = request.form.get("anonymous")

    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute(
            "INSERT INTO complaints (type, details, anonymous) VALUES (?, ?, ?)",
            (type_request, details, anonymous)
        )
        conn.commit()

    return redirect("/")


# 🔐 تسجيل دخول
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form.get("password") == "1234":
            session["admin"] = True
            return redirect("/admin")
    return render_template("login.html")


@app.route("/admin")
def admin():
    if not session.get("admin"):
        return redirect("/login")

    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM complaints ORDER BY id DESC")
        complaints = c.fetchall()

    count = len(complaints)

    return render_template("admin.html", complaints=complaints, count=count)
