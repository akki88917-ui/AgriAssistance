import os
from flask import Flask, render_template, request, session, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from database import init_db, get_db

app = Flask(__name__)
app.secret_key = "agri_assistance_2026_super_secure"
init_db()

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        pwd = generate_password_hash(request.form.get("password"))
        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)", (name, email, pwd))
            conn.commit()
            flash("Account created! Please login.")
            return redirect(url_for("login"))
        except:
            conn.rollback()
            flash("Email already exists.")
        finally:
            cur.close(); conn.close()
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        pwd = request.form.get("password")
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
        cur.close(); conn.close()
        if user and check_password_hash(user['password'], pwd):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            return redirect(url_for("dashboard"))
        flash("Invalid credentials.")
    return render_template("login.html")

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if 'user_id' not in session: return redirect(url_for("login"))
    result, treatment = None, None
    if request.method == "POST" and 'file' in request.files:
        if request.files['file'].filename != '':
            name = request.files['file'].filename.lower()
            if "tomato" in name:
                result, treatment = "Tomato Early Blight", "Remove infected leaves. Apply copper-based fungicide."
            else:
                result, treatment = "Healthy Plant", "Maintain regular irrigation and compost."
    return render_template("dashboard.html", result=result, treatment=treatment)

@app.route("/fertilizer", methods=["GET", "POST"])
def fertilizer():
    if 'user_id' not in session: return redirect(url_for("login"))
    advice = None
    if request.method == "POST":
        crop = request.form.get("crop")
        advice = f"General advice for {crop}: Apply NPK 19:19:19 balance fertilizer."
    return render_template("fertilizer.html", advice=advice)

@app.route("/market")
def market():
    data = [{"crop": "Wheat", "mandi": "Azadpur", "price": "2,250", "trend": "↑"}, {"crop": "Rice", "mandi": "Karnal", "price": "2,800", "trend": "↑"}]
    return render_template("market.html", market_data=data)

@app.route("/calendar")
def calendar_view(): return render_template("calendar.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
