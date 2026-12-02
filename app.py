import os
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
            flash("Registered successfully! Please log in.", "success")
            return redirect(url_for("login"))
        except Exception as e:
            conn.rollback()
            flash("Email already exists or error occurred!", "error")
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
            
        flash("Invalid email or password", "error")
    return render_template("login.html")

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    result, treatment = None, None
    if request.method == "POST":
        file = request.files.get('file')
        if file and file.filename != '':
            # Professional mock AI analysis engine
            filename = file.filename.lower()
            if "tomato" in filename or "spot" in filename:
                result = "Tomato Early Blight (Fungal Infection)"
                treatment = "Remove infected lower leaves immediately. Apply organic copper-based fungicide and ensure good air flow between plants."
            elif "yellow" in filename or "curl" in filename:
                result = "Yellow Leaf Curl Virus"
                treatment = "Usually spread by whiteflies. Apply organic neem oil spray and use yellow sticky traps around the farm."
            elif "rust" in filename:
                result = "Common Rust Infection"
                treatment = "Water at the soil level to keep foliage dry. Apply a sulfur-based organic spray."
            else:
                result = "Healthy Plant / Minor Nutrient Stress"
                treatment = "Plant looks stable! Ensure balanced watering, proper sunlight, and apply organic compost tea."
                
    return render_template("dashboard.html", result=result, treatment=treatment)

@app.route("/fertilizer", methods=["GET", "POST"])
def fertilizer():
    advice = None
    crop_name = None
    if request.method == "POST":
        crop_name = request.form.get("crop")
        soil_type = request.form.get("soil")
        
        # Customized Indian Agri-Calculator logic
        if crop_name == "Rice (Paddy)":
            advice = f"For {crop_name} in {soil_type} soil:
