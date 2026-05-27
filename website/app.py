from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3

app = Flask(__name__)
app.secret_key = "canteen_ultra_key"

# =========================
# DATABASE SETUP
# =========================
def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL, role TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS food (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, price REAL NOT NULL, stock INTEGER DEFAULT 10, category TEXT DEFAULT 'General', image_url TEXT DEFAULT '', is_special INTEGER DEFAULT 0)")
    c.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL, items_summary TEXT NOT NULL, total REAL NOT NULL, notes TEXT DEFAULT '', status TEXT DEFAULT 'Pending', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    
    # Ensure admin exists
    c.execute("SELECT * FROM users WHERE username=?", ("admin",))
    if not c.fetchone():
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", ("admin", "1234", "admin"))
    
    conn.commit()
    conn.close()

init_db()

def get_db():
    conn = sqlite3.connect("users.db")
    conn.row_factory = sqlite3.Row
    return conn

# =========================
# API ROUTES (FOR JS)
# =========================
@app.route("/api/check-status")
def api_check_status():
    if "user" not in session: return jsonify({"ready": 0})
    db = get_db()
    ready_count = db.execute("SELECT COUNT(*) FROM orders WHERE username=? AND status='Ready'", (session["user"],)).fetchone()[0]
    db.close()
    return jsonify({"ready": ready_count})

@app.route("/api/cart/add/<int:food_id>")
def api_add_to_cart(food_id):
    if "user" not in session: return jsonify({"success": False, "error": "Login required"})
    db = get_db()
    food = db.execute("SELECT * FROM food WHERE id=?", (food_id,)).fetchone()
    db.close()
    if not food or food["stock"] <= 0: return jsonify({"success": False, "error": "Out of stock"})
    
    cart = session.get("cart", {})
    fid = str(food_id)
    if fid in cart: cart[fid]["quantity"] += 1
    else: cart[fid] = {"name": food["name"], "price": food["price"], "quantity": 1}
    session["cart"] = cart
    session.modified = True
    return jsonify({"success": True, "cart_count": len(cart), "cart": cart})

# =========================
# MAIN ROUTES
# =========================
@app.route("/")
def home(): return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username=? AND password=?", (request.form["username"], request.form["password"])).fetchone()
        db.close()
        if user:
            session["user"], session["role"] = user["username"], user["role"]
            return redirect(url_for("admin_dashboard" if user["role"] == "admin" else "customer_dashboard"))
        flash("Invalid login")
    return render_template("login.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        db = get_db()
        try:
            db.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (request.form["username"], request.form["password"], "customer"))
            db.commit()
            return redirect(url_for("login"))
        except: flash("Username taken")
        finally: db.close()
    return render_template("signup.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/view-menu")
def view_menu():
    db = get_db()
    cat = request.args.get("category", "All")
    foods = db.execute("SELECT * FROM food" + ("" if cat == "All" else " WHERE category=?"), ([] if cat == "All" else [cat])).fetchall()
    cats = db.execute("SELECT DISTINCT category FROM food").fetchall()
    db.close()
    return render_template("view_menu.html", foods=foods, categories=cats, current_cat=cat)

@app.route("/checkout", methods=["POST"])
def checkout():
    if "user" not in session or not session.get("cart"): return redirect(url_for("view_menu"))
    db = get_db()
    total, items = 0, []
    for fid, item in session["cart"].items():
        db.execute("UPDATE food SET stock = stock - ? WHERE id = ?", (item["quantity"], fid))
        total += item["price"] * item["quantity"]
        items.append(f"{item['name']} (x{item['quantity']})")
    db.execute("INSERT INTO orders (username, items_summary, total, notes) VALUES (?, ?, ?, ?)", (session["user"], ", ".join(items), total, request.form.get("notes", "")))
    db.commit()
    db.close()
    session.pop("cart", None)
    return redirect(url_for("view_orders"))

@app.route("/view-orders")
def view_orders():
    if "user" not in session: return redirect(url_for("login"))
    db = get_db()
    orders = db.execute("SELECT * FROM orders " + ("" if session["role"] == "admin" else "WHERE username=? ") + "ORDER BY id DESC", ([] if session["role"] == "admin" else [session["user"]])).fetchall()
    db.close()
    return render_template("view_orders.html", orders=orders)

@app.route("/admin-dashboard")
def admin_dashboard():
    if session.get("role") != "admin": return redirect(url_for("login"))
    db = get_db()
    foods = db.execute("SELECT * FROM food").fetchall()
    stats = {"sales": db.execute("SELECT SUM(total) FROM orders").fetchone()[0] or 0, "orders": db.execute("SELECT COUNT(*) FROM orders").fetchone()[0], "low_stock": db.execute("SELECT COUNT(*) FROM food WHERE stock < 5").fetchone()[0]}
    db.close()
    return render_template("admin_dashboard.html", foods=foods, stats=stats)

@app.route("/customer-dashboard")
def customer_dashboard():
    if "user" not in session: return redirect(url_for("login"))
    db = get_db()
    ready = db.execute("SELECT COUNT(*) FROM orders WHERE username=? AND status='Ready'", (session["user"],)).fetchone()[0]
    db.close()
    return render_template("customer_dashboard.html", ready_orders=ready)

@app.route("/update-status/<int:order_id>/<string:status>")
def update_status(order_id, status):
    if session.get("role") == "admin":
        db = get_db()
        db.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
        db.commit()
        db.close()
    return redirect(url_for("view_orders"))

@app.route("/add-food", methods=["GET", "POST"])
def add_food():
    if session.get("role") != "admin": return "Denied"
    if request.method == "POST":
        db = get_db()
        db.execute("INSERT INTO food (name, price, stock, category, image_url, is_special) VALUES (?, ?, ?, ?, ?, ?)", (request.form["name"], request.form["price"], request.form["stock"], request.form["category"], request.form["image_url"], 1 if "is_special" in request.form else 0))
        db.commit()
        db.close()
        return redirect(url_for("admin_dashboard"))
    return render_template("add_food.html")

@app.route("/edit-food/<int:food_id>", methods=["GET", "POST"])
def edit_food(food_id):
    if session.get("role") != "admin": return "Denied"
    db = get_db()
    if request.method == "POST":
        db.execute("UPDATE food SET name=?, price=?, stock=?, category=?, image_url=?, is_special=? WHERE id=?", (request.form["name"], request.form["price"], request.form["stock"], request.form["category"], request.form["image_url"], 1 if "is_special" in request.form else 0, food_id))
        db.commit()
        db.close()
        return redirect(url_for("admin_dashboard"))
    food = db.execute("SELECT * FROM food WHERE id=?", (food_id,)).fetchone()
    db.close()
    return render_template("edit_food.html", food=food)

@app.route("/delete-food/<int:food_id>")
def delete_food(food_id):
    if session.get("role") == "admin":
        db = get_db()
        db.execute("DELETE FROM food WHERE id=?", (food_id,))
        db.commit()
        db.close()
    return redirect(url_for("admin_dashboard"))

@app.route("/remove-from-cart/<int:food_id>")
def remove_from_cart(food_id):
    cart = session.get("cart", {})
    if str(food_id) in cart:
        del cart[str(food_id)]
        session["cart"] = cart
        session.modified = True
    return redirect(url_for("view_cart"))

@app.route("/view-cart")
def view_cart():
    cart = session.get("cart", {})
    total = sum(i["price"] * i["quantity"] for i in cart.values())
    return render_template("cart.html", cart=cart, total=total)

if __name__ == "__main__":
    app.run(debug=True)
