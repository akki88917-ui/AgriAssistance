import os
import requests
from flask import Flask, render_template, request, session, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from database import init_db, get_db

app = Flask(__name__)
app.secret_key = "agri_secret_super_secure_key"

# Initialize database tables on startup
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
            flash("Registered successfully!")
            return redirect(url_for("login"))
        except:
            conn.rollback()
            flash("Email already exists!", "error")
        finally:
            cur.close()
            conn.close()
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
        cur.close()
        conn.close()
        if user and check_password_hash(user['password'], pwd):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            return redirect(url_for("dashboard"))
        flash("Invalid credentials", "error")
    return render_template("login.html")

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if 'user_id' not in session: return redirect(url_for("login"))
    result, treatment = None, None
    if request.method == "POST" and 'file' in request.files:
        file = request.files['file']
        if file.filename != '':
            filename = file.filename.lower()
            if "tomato" in filename:
                result = "Tomato Early Blight"
                treatment = "Remove infected leaves. Apply organic copper fungicide."
            else:
                result = "Healthy / Minor Stress"
                treatment = "Maintain regular watering and organic compost."
    return render_template("dashboard.html", result=result, treatment=treatment)

@app.route("/fertilizer", methods=["GET", "POST"])
def fertilizer():
    advice = None
    if request.method == "POST":
        crop = request.form.get("crop")
        advice = f"General advice for {crop}: Apply balanced organic manure and NPK 19:19:19 for best soil health."
    return render_template("fertilizer.html", advice=advice)

@app.route("/market")
def market():
    data = [
        {"crop": "Wheat", "mandi": "Azadpur, Delhi", "price": "2,250", "trend": "↑ +50"},
        {"crop": "Onion", "mandi": "Lasalgaon, Nashik", "price": "3,100", "trend": "↑ +120"},
        {"crop": "Tomato", "mandi": "Bangalore", "price": "1,800", "trend": "↓ -30"}
    ]
    return render_template("market.html", market_data=data)

@app.route("/calendar")
def calendar_view(): return render_template("calendar.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
