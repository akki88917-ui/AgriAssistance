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
        soil = request.form.get("soil")
        try:
            area = float(request.form.get("area", 1))
        except ValueError:
            area = 1.0
            
        unit = request.form.get("unit", "Acres")
        
        # Convert Hectares to Acres if needed (1 Hectare = ~2.47 Acres)
        acres = area * 2.47 if unit == "Hectares" else area

        # Calculation logic for popular Indian crops (per Acre quantities)
        if crop == "Rice (Paddy)":
            urea = round(50 * acres, 1)
            dap = round(30 * acres, 1)
            mop = round(20 * acres, 1)
            advice = f"For {area} {unit} ({acres:.1f} acres) of {crop} in {soil} soil: Apply <strong>{urea} kg Urea</strong>, <strong>{dap} kg DAP</strong>, and <strong>{mop} kg MOP</strong>. Split the Urea dose across planting, tillering, and flowering stages."
        elif crop == "Wheat":
            urea = round(45 * acres, 1)
            dap = round(25 * acres, 1)
            advice = f"For {area} {unit} of {crop} in {soil} soil: Apply <strong>{urea} kg Urea</strong> and <strong>{dap} kg DAP</strong>. Give the first irrigation and nitrogen dose at Crown Root Initiation (21 days)."
        elif crop == "Cotton":
            urea = round(60 * acres, 1)
            npk = round(40 * acres, 1)
            advice = f"For {area} {unit} of {crop}: Apply <strong>{urea} kg Urea</strong> and <strong>{npk} kg NPK Complex</strong>. Ensure micronutrients like Boron and Magnesium are sprayed if leaves turn reddish."
        elif crop == "Tomato" or crop == "Potato":
            urea = round(55 * acres, 1)
            dap = round(35 * acres, 1)
            potash = round(30 * acres, 1)
            advice = f"For {area} {unit} of {crop}: Apply <strong>{urea} kg Urea</strong>, <strong>{dap} kg DAP</strong>, and <strong>{potash} kg Potash</strong> along with heavy organic farmyard manure (FYM)."
        else:
            urea = round(40 * acres, 1)
            npk = round(30 * acres, 1)
            advice = f"General recommendation for {area} {unit} of {crop}: Apply <strong>{urea} kg Urea</strong> and <strong>{npk} kg NPK 19:19:19</strong> combined with organic vermicompost."

    return render_template("fertilizer.html", advice=advice)
@app.route("/market")
def market():
    if 'user_id' not in session: return redirect(url_for("login"))
    
    # Weekly market data with current vs last week prices (₹ per Quintal)
    data = [
        {"crop": "Wheat (गेहूं)", "mandi": "Azadpur, Delhi", "current_price": "2,250", "last_week": "2,200", "trend": "↑ +₹50"},
        {"crop": "Rice / Paddy (धान)", "mandi": "Karnal, Haryana", "current_price": "2,850", "last_week": "2,830", "trend": "↑ +₹20"},
        {"crop": "Onion (प्याज)", "mandi": "Lasalgaon, Nashik", "current_price": "3,100", "last_week": "2,980", "trend": "↑ +₹120"},
        {"crop": "Tomato (टमाटर)", "mandi": "Kolar, Bangalore", "current_price": "1,800", "last_week": "1,830", "trend": "↓ -₹30"},
        {"crop": "Potato (आलू)", "mandi": "Agra, Uttar Pradesh", "current_price": "1,500", "last_week": "1,490", "trend": "↑ +₹10"},
        {"crop": "Soybean (सोयाबीन)", "mandi": "Indore, MP", "current_price": "4,600", "last_week": "4,555", "trend": "↑ +₹45"},
        {"crop": "Cotton (कपास)", "mandi": "Rajkot, Gujarat", "current_price": "7,200", "last_week": "7,300", "trend": "↓ -₹100"},
        {"crop": "Banana (केला)", "mandi": "Jalgaon, Maharashtra", "current_price": "2,400", "last_week": "2,350", "trend": "↑ +₹50"},
        {"crop": "Apple (सेब)", "mandi": "Shimla, Himachal", "current_price": "8,500", "last_week": "8,350", "trend": "↑ +₹150"}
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
