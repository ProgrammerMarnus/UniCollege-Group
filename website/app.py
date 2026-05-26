from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Home page
@app.route("/")
def home():
    return render_template("index.html")


# LOGIN (Admin + Customer)
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        # Admin login
        if username == "admin" and password == "1234":
            return redirect(url_for("admin_dashboard"))

        # Customer login
        elif username == "user" and password == "1234":
            return redirect(url_for("customer_dashboard"))

        else:
            return "Invalid Login"

    return render_template("login.html")


# SIGNUP PAGE (basic for now)
@app.route("/signup")
def signup():
    return render_template("signup.html")


# DASHBOARDS
@app.route("/customer-dashboard")
def customer_dashboard():
    return render_template("customer_dashboard.html")


@app.route("/admin-dashboard")
def admin_dashboard():
    return render_template("admin_dashboard.html")


# MENU / FOOD SYSTEM (placeholders for now)
@app.route("/add-food")
def add_food():
    return "<h1>Add Food Page</h1>"


@app.route("/view-menu")
def view_menu():
    return "<h1>View Menu Page</h1>"


@app.route("/place-order")
def place_order():
    return "<h1>Place Order Page</h1>"


@app.route("/view-orders")
def view_orders():
    return "<h1>View Orders Page</h1>"


# RUN APP
if __name__ == "__main__":
    app.run(debug=True)