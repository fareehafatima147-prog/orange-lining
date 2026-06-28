from flask import Flask, render_template, request, redirect, session
import importlib.util, sys
spec = importlib.util.spec_from_file_location("main", "Source Code.py")
main = importlib.util.module_from_spec(spec)
spec.loader.exec_module(main)

app = Flask(__name__)
app.secret_key = "orangelining123"

@app.route("/")
def index():
    return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        users = main.read_key_value(main.USERS_FILE)
        if username in users and users[username] == password:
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
        users = main.read_key_value(main.USERS_FILE)
        if username in users:
            error = "Username already exists"
        else:
            users[username] = password
            main.write_key_value(main.USERS_FILE, users)
            return redirect("/login")
    return render_template("register.html", error=error)

@app.route("/home")
def home():
    if "user" not in session:
        return redirect("/login")
    user = session["user"]
    balance = main.get_balance(user)
    active_pass = main.get_pass(user)
    points = main.get_points(user)
    return render_template("home.html", user=user, balance=balance, active_pass=active_pass, points=points)

@app.route("/load_balance", methods=["POST"])
def load_balance():
    if "user" not in session:
        return redirect("/login")
    user = session["user"]
    amount = int(request.form["amount"])
    balances = main.read_key_value(main.BALANCE_FILE)
    balances[user] = str(main.get_balance(user) + amount)
    main.write_key_value(main.BALANCE_FILE, balances)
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
        if main.get_balance(user) < price:
            message = "Insufficient balance"
        else:
            balances = main.read_key_value(main.BALANCE_FILE)
            balances[user] = str(main.get_balance(user) - price)
            main.write_key_value(main.BALANCE_FILE, balances)
            passes_data = main.read_key_value(main.PASSES_FILE)
            passes_data[user] = pass_name
            main.write_key_value(main.PASSES_FILE, passes_data)
            message = f"{pass_name} pass purchased successfully!"
    active_pass = main.get_pass(user)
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
        stations = abs(end - start)
        fare = min(main.BASE_FARE + stations * 2, main.MAX_FARE)

        if payment == "pass":
            if main.get_pass(user):
                main.add_points(user, stations)
                main.add_trip(user)
                main.add_station_visit(user, start, end)
                main.check_and_award_badge(user)
                message = "Trip covered by pass ✅"
            else:
                message = "No active pass!"

        elif payment == "points":
            if main.get_points(user) >= 100:
                points_data = main.read_key_value(main.POINTS_FILE)
                points_data[user] = str(main.get_points(user) - 30)
                main.write_key_value(main.POINTS_FILE, points_data)
                main.add_trip(user)
                main.add_station_visit(user, start, end)
                main.check_and_award_badge(user)
                message = "Trip paid using points 🎉"
            else:
                message = "Not enough points!"

        elif payment == "balance":
            if main.get_balance(user) >= fare:
                balances = main.read_key_value(main.BALANCE_FILE)
                balances[user] = str(main.get_balance(user) - fare)
                main.write_key_value(main.BALANCE_FILE, balances)
                main.add_points(user, stations)
                main.add_trip(user)
                main.add_station_visit(user, start, end)
                main.check_and_award_badge(user)
                message = f"Fare of Rs {fare} deducted 💳"
            else:
                message = "Insufficient balance!"

    return render_template("trip.html", stations=main.STATIONS, message=message, rush=rush)
@app.route("/logout")

def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)