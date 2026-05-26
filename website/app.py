from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"


# =========================
# DATABASE SETUP
# =========================
def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()

    # USERS
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)

    # FOOD MENU
    c.execute("""
        CREATE TABLE IF NOT EXISTS food (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER DEFAULT 10
        )
    """)

    # ORDERS
    c.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            food_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            total REAL NOT NULL
        )
    """)

    conn.commit()
    conn.close()


init_db()


# =========================
# CREATE ADMIN
# =========================
def create_admin():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()

    c.execute("SELECT * FROM users WHERE username=?", ("admin",))
    if not c.fetchone():
        c.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            ("admin", "1234", "admin")
        )

    conn.commit()
    conn.close()


create_admin()


# =========================
# HOME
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
            session["user"] = username
            session["role"] = user[0]

            if user[0] == "admin":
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
# LOGOUT
# =========================
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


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
            "INSERT INTO food (name, price, stock) VALUES (?, ?, ?)",
            (name, price, 10)
        )

        conn.commit()
        conn.close()

        return redirect(url_for("admin_dashboard"))

    return render_template("add_food.html")


# =========================
# DELETE FOOD
# =========================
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


# =========================
# EDIT FOOD (FIXED)
# =========================
@app.route("/edit-food/<int:food_id>", methods=["GET", "POST"])
def edit_food(food_id):
    if session.get("role") != "admin":
        return "Access denied"

    conn = sqlite3.connect("users.db")
    c = conn.cursor()

    if request.method == "POST":
        name = request.form["name"]
        price = request.form["price"]
        stock = request.form.get("stock", 10)

        c.execute(
            "UPDATE food SET name=?, price=?, stock=? WHERE id=?",
            (name, price, stock, food_id)
        )

        conn.commit()
        conn.close()
        return redirect(url_for("admin_dashboard"))

    c.execute("SELECT * FROM food WHERE id=?", (food_id,))
    food = c.fetchone()

    conn.close()
    return render_template("edit_food.html", food=food)


# =========================
# PLACE ORDER (FIXED)
# =========================
@app.route("/place-order/<int:food_id>")
def place_order(food_id):
    if "user" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("users.db")
    c = conn.cursor()

    c.execute("SELECT name, price, stock FROM food WHERE id=?", (food_id,))
    food = c.fetchone()

    if not food:
        return "Food not found"

    name, price, stock = food

    if stock <= 0:
        return "Out of stock"

    quantity = 1
    total = price * quantity

    c.execute(
        "INSERT INTO orders (food_name, quantity, total) VALUES (?, ?, ?)",
        (name, quantity, total)
    )

    c.execute(
        "UPDATE food SET stock = stock - 1 WHERE id=?",
        (food_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("view_orders"))


# =========================
# VIEW ORDERS
# =========================
@app.route("/view-orders")
def view_orders():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()

    c.execute("SELECT * FROM orders")
    orders = c.fetchall()

    conn.close()

    return render_template("orders.html", orders=orders)


# =========================
# MENU
# =========================
@app.route("/view-menu")
def view_menu():
    return "<h1>Menu Page Working</h1>"


# =========================
# RUN APP
# =========================
if __name__ == "__main__":
    app.run(debug=True)