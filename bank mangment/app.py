from flask import Flask, render_template, request, redirect, session
from db_config import get_db_connection

app = Flask(__name__)
app.secret_key = "secret123"  # for session

# Home Page
@app.route("/")
def index():
    return render_template("index.html")

# Register
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO users (name, email, password, balance) VALUES (%s, %s, %s, %s)",
                    (name, email, password, 0.0))
        conn.commit()
        cur.close()
        conn.close()
        return redirect("/login")
    return render_template("register.html")

# Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user:
            session["user_id"] = user["id"]
            return redirect("/dashboard")
        else:
            return "Invalid Credentials!"
    return render_template("login.html")

# Dashboard
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM users WHERE id=%s", (session["user_id"],))
    user = cur.fetchone()
    cur.close()
    conn.close()
    return render_template("dashboard.html", user=user)

# Deposit / Withdraw
@app.route("/transaction", methods=["GET", "POST"])
def transaction():
    if "user_id" not in session:
        return redirect("/login")

    if request.method == "POST":
        amount = float(request.form["amount"])
        t_type = request.form["type"]

        conn = get_db_connection()
        cur = conn.cursor()
        if t_type == "deposit":
            cur.execute("UPDATE users SET balance = balance + %s WHERE id = %s", (amount, session["user_id"]))
        elif t_type == "withdraw":
            cur.execute("UPDATE users SET balance = balance - %s WHERE id = %s", (amount, session["user_id"]))
        conn.commit()
        cur.close()
        conn.close()
        return redirect("/dashboard")

    return render_template("transaction.html")

# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
