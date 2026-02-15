from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3

app = Flask(__name__)
app.secret_key = "power_secret_key_2025"

DB_NAME = "power.db"


# إنشاء قاعدة البيانات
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


# الصفحة الرئيسية
@app.route("/")
def home():
    success = request.args.get("success")
    return render_template("index.html", success=success)


# إرسال الطلب
@app.route("/submit", methods=["POST"])
def submit():
    type_request = request.form.get("type")
    details = request.form.get("details")
    anonymous = request.form.get("anonymous")

    if not type_request or not details:
        return redirect("/")

    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute(
            "INSERT INTO complaints (type, details, anonymous) VALUES (?, ?, ?)",
            (type_request, details, anonymous)
        )
        conn.commit()

    return redirect("/?success=1")


# 🔐 تسجيل دخول الأدمن
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = request.form.get("password")

        if password == "1234":  # غير الباسورد هنا
            session["admin"] = True
            return redirect("/admin")

    return render_template("login.html")


# صفحة الأدمن
@app.route("/admin")
def admin():
    if not session.get("admin"):
        return redirect("/login")

    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM complaints ORDER BY id DESC")
        data = c.fetchall()

    return render_template("admin.html", complaints=data)


# مسح كل البيانات
@app.route("/delete_all", methods=["POST"])
def delete_all():
    if not session.get("admin"):
        return redirect("/login")

    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute("DELETE FROM complaints")
        conn.commit()

    return redirect("/admin")


# تسجيل خروج
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
