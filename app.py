@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        pwd = generate_password_hash(request.form.get("password"))
        conn = get_db()
        cur = conn.cursor() # Use cursor
        try:
            cur.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)", (name, email, pwd))
            conn.commit()
            flash("Registered successfully!")
            return redirect(url_for("login"))
        except Exception as e:
            conn.rollback()
            flash("Email already exists or Error occurred", "error")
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
        cur = conn.cursor() # Use cursor
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
        cur.close()
        conn.close()
        
        if user and check_password_hash(user['password'], pwd):
            session['user_id'] = user['id']
            return redirect(url_for("dashboard"))
        flash("Invalid credentials", "error")
    return render_template("login.html")
