from flask import Flask, render_template, request, redirect, session
import importlib.util, sys
import database as db

spec = importlib.util.spec_from_file_location("main", "Source Code.py")
main = importlib.util.module_from_spec(spec)
spec.loader.exec_module(main)

app = Flask(__name__)
app.secret_key = "orangelining123"

db.init_db()

@app.route("/")
def index():
    return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if db.login_user(username, password):
            session["user"] = username
            return redirect("/home")
        else:
            error = "Invalid username or password"
    return render_template("login.html", error=error)

@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if db.user_exists(username):
            error = "Username already exists"
        else:
            db.register_user(username, password)
            return redirect("/login")
    return render_template("register.html", error=error)

@app.route("/home")
def home():
    if "user" not in session:
        return redirect("/login")
    user = session["user"]
    balance = db.get_balance(user)
    active_pass = db.get_pass(user)
    return render_template("home.html", user=user, balance=balance, active_pass=active_pass)

@app.route("/load_balance", methods=["POST"])
def load_balance():
    if "user" not in session:
        return redirect("/login")
    user = session["user"]
    amount = int(request.form["amount"])
    db.load_balance(user, amount)
    return redirect("/home")

@app.route("/passes", methods=["GET", "POST"])
def passes():
    if "user" not in session:
        return redirect("/login")
    user = session["user"]
    message = None
    if request.method == "POST":
        pass_name = request.form["pass_type"]
        price = main.PASSES_PRICES[pass_name]
        if db.get_balance(user) < price:
            message = "Insufficient balance"
        else:
            db.deduct_balance(user, price)
            db.set_pass(user, pass_name)
            message = f"{pass_name} pass purchased successfully!"
    active_pass = db.get_pass(user)
    return render_template("passes.html", passes=main.PASSES_PRICES, active_pass=active_pass, message=message)

@app.route("/trip", methods=["GET", "POST"])
def trip():
    if "user" not in session:
        return redirect("/login")
    user = session["user"]
    message = None
    rush = main.rush_hour_suggestion()

    if request.method == "POST":
        start = int(request.form["start"])
        end = int(request.form["end"])
        payment = request.form["payment"]
        stations_count = abs(end - start)
        fare = min(main.BASE_FARE + stations_count * 2, main.MAX_FARE)
        start_station = main.STATIONS[start - 1]
        end_station = main.STATIONS[end - 1]

        if payment == "pass":
            if db.get_pass(user):
                db.add_points(user, stations_count)
                db.add_trip(user, start_station, end_station, 0, "pass")
                db.add_station_visit(user, start_station)
                db.add_station_visit(user, end_station)
                badge = db.check_and_award_badge(user)
                message = "Trip covered by pass ✅"
                if badge:
                    message += f" 🎉 Badge unlocked: {badge}!"
            else:
                message = "No active pass!"

        elif payment == "points":
            if db.get_points(user) >= 30:
                db.deduct_points(user, 30)
                db.add_trip(user, start_station, end_station, 0, "points")
                db.add_station_visit(user, start_station)
                db.add_station_visit(user, end_station)
                badge = db.check_and_award_badge(user)
                message = "Trip paid using points 🎉"
                if badge:
                    message += f" 🎉 Badge unlocked: {badge}!"
            else:
                message = "Not enough points!"

        elif payment == "balance":
            if db.get_balance(user) >= fare:
                db.deduct_balance(user, fare)
                db.add_points(user, stations_count)
                db.add_trip(user, start_station, end_station, fare, "balance")
                db.add_station_visit(user, start_station)
                db.add_station_visit(user, end_station)
                badge = db.check_and_award_badge(user)
                message = f"Fare of Rs {fare} deducted 💳"
                if badge:
                    message += f" 🎉 Badge unlocked: {badge}!"
            else:
                message = "Insufficient balance!"

    return render_template("planatrip.html", stations=main.STATIONS, message=message, rush=rush)

@app.route("/points", methods=["GET", "POST"])
def points():
    if "user" not in session:
        return redirect("/login")
    user = session["user"]
    message = None

    if request.method == "POST":
        if db.get_points(user) >= 100:
            db.deduct_points(user, 100)
            db.load_balance(user, 50)
            message = "100 points redeemed for Rs 50 balance! 🎉"
        else:
            message = "You need 100 points to redeem!"

    pts = db.get_points(user)
    badge = db.get_badge(user)
    return render_template("pointsandbadges.html", points=pts, badge=badge, message=message)

@app.route("/faqs")
def faqs():
    return render_template("FAQs.html")

@app.route("/how-it-works")
def how_it_works():
    return render_template("How It Works.html")

@app.route("/fare-guide")
def fare_guide():
    return render_template("Fare & Pass Guide.html")

@app.route("/forgot")
def forgot():
    return render_template("forgot.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)