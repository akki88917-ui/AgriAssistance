import os
from flask import Flask, render_template, request, session, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from database import init_db, get_db
from datetime import datetime

app = Flask(__name__)
app.secret_key = "agri_assistance_final_secure_key_2026"

# Run database setup on startup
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
            flash("Account created successfully! Please sign in.", "success")
            return redirect(url_for("login"))
        except:
            conn.rollback()
            flash("User with this email already exists.", "error")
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
        flash("Invalid email or password.", "error")
    return render_template("login.html")

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if 'user_id' not in session: return redirect(url_for("login"))
    result, treatment = None, None
    if request.method == "POST" and 'file' in request.files:
        file = request.files['file']
        if file.filename != '':
            name = file.filename.lower()
            if "tomato" in name:
                result = "Tomato Early Blight"
                treatment = "Prune lower leaves and apply organic copper fungicide."
            elif "yellow" in name or "curl" in name:
                result = "Yellow Leaf Curl Virus"
                treatment = "Apply neem oil spray and remove infected plants."
            else:
                result = "Healthy Leaf / Minor Stress"
                treatment = "Maintain regular organic compost and balanced watering."
    return render_template("dashboard.html", result=result, treatment=treatment)

@app.route("/fertilizer", methods=["GET", "POST"])
def fertilizer():
    if 'user_id' not in session: return redirect(url_for("login"))
    advice = None
    if request.method == "POST":
        crop = request.form.get("crop")
        if crop == "Rice": 
            advice = "Recommended per acre: 50kg Urea, 30kg DAP, and 15kg MOP applied in split doses."
        elif crop == "Wheat": 
            advice = "Recommended per acre: 45kg Nitrogen, 20kg Phosphorus. Apply first dose at crown root initiation."
        elif crop == "Tomato":
            advice = "Recommended per acre: High organic compost, 60kg Nitrogen, and regular calcium sprays."
        else: 
            advice = "Use a balanced NPK 19:19:19 organic manure mix for optimal soil health."
    return render_template("fertilizer.html", advice=advice)

@app.route("/market")
def market():
    if 'user_id' not in session: return redirect(url_for("login"))
    data = [{"crop": "Wheat", "mandi": "Azadpur", "price": "2,250", "trend": "↑"},
            {"crop": "Rice", "mandi": "Karnal", "price": "2,800", "trend": "↑"},
            {"crop": "Tomato", "mandi": "Delhi", "price": "1,800", "trend": "↓"}]
    return render_template("market.html", market_data=data)

@app.route("/calendar")
def calendar_view(): return render_template("calendar.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
