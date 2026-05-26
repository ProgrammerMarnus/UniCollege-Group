from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)

# SECRET KEY (must be before session)
app.secret_key = "secret123"


# =========================
# DATABASE SETUP
# =========================
def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()

    # USERS TABLE
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)

    # FOOD TABLE
    c.execute("""
        CREATE TABLE IF NOT EXISTS food (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL
        )
    """)
    # ORDERS TABLE
    c.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        food_name TEXT NOT NULL,
        price REAL NOT NULL,
        customer TEXT NOT NULL
    )
    """)
    

    conn.commit()
    conn.close()


# =========================
# CREATE DEFAULT ADMIN
# =========================
def create_admin():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()

    # safety: ensure users table exists first
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)

    c.execute("SELECT * FROM users WHERE username=?", ("admin",))
    if not c.fetchone():
        c.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            ("admin", "1234", "admin")
        )

    conn.commit()
    conn.close()


# =========================
# INIT (IMPORTANT ORDER FIX)
# =========================
init_db()
create_admin()


# =========================
# HOME PAGE
# =========================
@app.route("/")
def home():
    return render_template("index.html")


# =========================
# LOGIN
# =========================
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        c = conn.cursor()

        c.execute(
            "SELECT role FROM users WHERE username=? AND password=?",
            (username, password)
        )
        user = c.fetchone()
        conn.close()

        if user:
            role = user[0]

            session["user"] = username
            session["role"] = role

            if role == "admin":
                return redirect(url_for("admin_dashboard"))
            else:
                return redirect(url_for("customer_dashboard"))

        return "Invalid login"

    return render_template("login.html")


# =========================
# SIGNUP
# =========================
@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        c = conn.cursor()

        try:
            c.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                (username, password, "customer")
            )
            conn.commit()
        except:
            return "User already exists"

        conn.close()

        return redirect(url_for("login"))

    return render_template("signup.html")


# =========================
# DASHBOARDS
# =========================
@app.route("/customer-dashboard")
def customer_dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("customer_dashboard.html")


@app.route("/admin-dashboard")
def admin_dashboard():
    if session.get("role") != "admin":
        return "Access denied"

    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("SELECT * FROM food")
    foods = c.fetchall()
    conn.close()

    return render_template("admin_dashboard.html", foods=foods)


# =========================
# ADD FOOD
# =========================
@app.route("/add-food", methods=["GET", "POST"])
def add_food():

    if session.get("role") != "admin":
        return "Access denied"

    if request.method == "POST":

        name = request.form["name"]
        price = request.form["price"]

        conn = sqlite3.connect("users.db")
        c = conn.cursor()

        c.execute(
            "INSERT INTO food (name, price) VALUES (?, ?)",
            (name, price)
        )

        conn.commit()
        conn.close()

        return redirect(url_for("admin_dashboard"))

    return render_template("add_food.html")


# =========================
# PLACEHOLDERS
# =========================
@app.route("/view-menu")
def view_menu():

    conn = sqlite3.connect("users.db")
    c = conn.cursor()

    c.execute("SELECT * FROM food")
    foods = c.fetchall()

    conn.close()

    return render_template("view_menu.html", foods=foods)


@app.route("/place-order/<int:food_id>")
def place_order(food_id):

    if "user" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("users.db")
    c = conn.cursor()

    # get food item
    c.execute("SELECT name, price FROM food WHERE id=?", (food_id,))
    food = c.fetchone()

    if food:
        c.execute(
            "INSERT INTO orders (food_name, price, customer) VALUES (?, ?, ?)",
            (food[0], food[1], session["user"])
        )

        conn.commit()

    conn.close()

    return redirect(url_for("view_menu"))


@app.route("/view-orders")
def view_orders():

    if session.get("role") != "admin":
        return "Access denied"

    conn = sqlite3.connect("users.db")
    c = conn.cursor()

    c.execute("SELECT * FROM orders")
    orders = c.fetchall()

    conn.close()

    return render_template("view_orders.html", orders=orders)

@app.route("/delete-food/<int:food_id>")
def delete_food(food_id):

    if session.get("role") != "admin":
        return "Access denied"

    conn = sqlite3.connect("users.db")
    c = conn.cursor()

    c.execute("DELETE FROM food WHERE id=?", (food_id,))

    conn.commit()
    conn.close()

    return redirect(url_for("admin_dashboard"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/place-order")
def place_order_page():
    return redirect(url_for("view_menu"))


# =========================
# RUN APP
# =========================
if __name__ == "__main__":
    app.run(debug=True)