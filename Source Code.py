import sys
from datetime import datetime

#files
USERS_FILE = "users.txt"
BALANCE_FILE = "balances.txt"
POINTS_FILE = "points.txt"
PASSES_FILE = "passes.txt"
BADGES_FILE = "badges.txt"
TRIPS_FILE = "trips.txt"
STATIONS_VISITED_FILE = "stations_visited.txt"

#constants
BASE_FARE = 20
MAX_FARE = 50

PASSES_PRICES = {
    "Daily": 200,
    "Weekly": 300,
    "Monthly": 500
}

STATIONS = [
    "Dera Gujran", "Islam Park", "Salamatpura", "Mahmood Booti", "Pakistan Mint",
    "Shalamar Garden", "Baghbanpura", "UET", "Sultanpura", "Railway Station",
    "Lakshmi", "GPO", "Anarkali", "Chaburji", "Gulshan-e-Ravi", "Samnabad",
    "Bund Road", "Salahudin Road", "Khatam-e-Nabuwat", "Sabzazar", "Awan Town",
    "Wahdat Road", "Hanjarwal", "Canal View", "Thokar Niaz Baig", "Ali Town"
]

#file handling
def read_key_value(file):
    data = {}
    try:
        with open(file, "r") as f:
            for line in f:
                k, v = line.strip().split(",")
                data[k] = v
    except FileNotFoundError:
        pass
    return data

def write_key_value(file, data):
    with open(file, "w") as f:
        for k, v in data.items():
            f.write(f"{k},{v}\n")

#users
def register():
    users = read_key_value(USERS_FILE)

    while True:
        username = input("Choose username/email: ")
        if username in users:
            print("Username already exists.\n")
        else:
            break

    password = input("Create password: ")
    users[username] = password
    write_key_value(USERS_FILE, users)

    print("Registration successful. Please login.\n")

def login():
    users = read_key_value(USERS_FILE)

    while True:
        username = input("Username/email: ")

        if username not in users:
            ch = input("User not found. Register? (yes/no): ").lower()
            if ch == "yes":
                register()
                users = read_key_value(USERS_FILE)
            continue

        password = input("Password: ")
        if users.get(username) == password:
            print("\nLogin successful!\n")
            return username
        else:
            print("Incorrect password.\n")

#menu
def display_choices(options, title):
    print(f"\n--- {title} ---")
    for i, opt in enumerate(options, 1):
        print(f"{i}. {opt}")

    while True:
        try:
            c = int(input("Enter choice: "))
            if 1 <= c <= len(options):
                return c
        except ValueError:
            pass
        print("Invalid choice.\n")

#balance
def get_balance(user):
    return int(read_key_value(BALANCE_FILE).get(user, 0))

def load_balance(user):
    amount = int(input("Enter amount to load: "))
    balances = read_key_value(BALANCE_FILE)
    balances[user] = str(get_balance(user) + amount)
    write_key_value(BALANCE_FILE, balances)
    print("Balance loaded successfully.\n")

#passes
def get_pass(user):
    return read_key_value(PASSES_FILE).get(user)

def buy_pass(user):
    pass_options = [
    f"Daily – Rs {PASSES_PRICES['Daily']}",
    f"Weekly – Rs {PASSES_PRICES['Weekly']}",
    f"Monthly – Rs {PASSES_PRICES['Monthly']}"
    ]

    choice = display_choices(pass_options, "Buy Pass")

    pass_name = list(PASSES_PRICES.keys())[choice - 1]
    price = PASSES_PRICES[pass_name]

    if get_balance(user) < price:
        print("Insufficient balance.\n")
        return

    balances = read_key_value(BALANCE_FILE)
    balances[user] = str(get_balance(user) - price)
    write_key_value(BALANCE_FILE, balances)

    passes = read_key_value(PASSES_FILE)
    passes[user] = pass_name
    write_key_value(PASSES_FILE, passes)

    print(f"{pass_name} pass purchased successfully.\n")

def view_pass(user):
    p = get_pass(user)
    print(f"Active pass: {p}\n" if p else "No active pass.\n")

#points
def get_points(user):
    return int(read_key_value(POINTS_FILE).get(user, 0))

def add_points(user, stations):
    pts = 2 if stations <= 3 else 4 if stations <= 6 else 6
    points = read_key_value(POINTS_FILE)
    points[user] = str(get_points(user) + pts)
    write_key_value(POINTS_FILE, points)

def view_points(user):
    print(f"\nYou have {get_points(user)} points.")
    print("100 points = free trip\n")

#badges
def view_badges(user):
    badge = read_key_value(BADGES_FILE).get(user)
    print(f"Badge earned: {badge}\n" if badge else "No badges yet.\n")

def add_trip(user):
    trips = read_key_value(TRIPS_FILE)
    trips[user] = str(int(trips.get(user, 0)) + 1)
    write_key_value(TRIPS_FILE, trips)

def add_station_visit(user, start, end):
    visits = read_key_value(STATIONS_VISITED_FILE)
    visited = set(visits.get(user, "").split("|")) if visits.get(user) else set()
    visited.add(STATIONS[start - 1])
    visited.add(STATIONS[end - 1])
    visits[user] = "|".join(visited)
    write_key_value(STATIONS_VISITED_FILE, visits)

def check_and_award_badge(user):
    badges = read_key_value(BADGES_FILE)
    if user in badges:
        return

    trips = int(read_key_value(TRIPS_FILE).get(user, 0))
    stations = read_key_value(STATIONS_VISITED_FILE).get(user, "")
    unique = len(stations.split("|")) if stations else 0

    if trips >= 10:
        badges[user] = "Frequent Rider"
    elif unique >= 10:
        badges[user] = "Explorer"
    else:
        return

    write_key_value(BADGES_FILE, badges)
    print(f"🎉 Badge unlocked: {badges[user]}!")

#trip
def rush_hour_suggestion():
    hour = datetime.now().hour

    if 7 <= hour <= 10 or 16 <= hour <= 19:
        return "⚠️ Rush hour detected. Expect crowding and possible delays."
    else:
        return "✅ Non-rush hour. Comfortable travel expected."

def plan_trip(user):
    for i, s in enumerate(STATIONS, 1):
        print(f"{i}. {s}")

    start = int(input("\nStart station number: "))
    end = int(input("End station number: "))

    stations = abs(end - start)
    fare = min(BASE_FARE + stations * 2, MAX_FARE)

    print(rush_hour_suggestion())


    while True:
        choice = display_choices(
            ["Use Pass", "Use Points", "Use Balance", "Cancel"],
            "Payment Method"
        )

        #pass
        if choice == 1:
            if get_pass(user):
                print("Trip covered by pass ✅\n")
                add_points(user, stations)
                break
            else:
                retry = input("No pass. Use balance instead? (yes/no): ").lower()
                if retry == "yes":
                    choice = 3
                else:
                    return

        #points
        if choice == 2:
            if get_points(user) >= 100:
                points = read_key_value(POINTS_FILE)
                points[user] = str(get_points(user) - 30)
                write_key_value(POINTS_FILE, points)
                print("Trip paid using points 🎉\n")
                break
            else:
                retry = input("Not enough points. Use balance instead? (yes/no): ").lower()
                if retry == "yes":
                    choice = 3
                else:
                    return

        #balance
        if choice == 3:
            if get_balance(user) >= fare:
                balances = read_key_value(BALANCE_FILE)
                balances[user] = str(get_balance(user) - fare)
                write_key_value(BALANCE_FILE, balances)
                print("Fare deducted 💳\n")
                add_points(user, stations)
                break
            else:
                retry = input("Insufficient balance. Load balance? (yes/no): ").lower()
                if retry == "yes":
                    load_balance(user)
                else:
                    return

        if choice == 4:
            return

    add_trip(user)
    add_station_visit(user, start, end)
    check_and_award_badge(user)
    print("Trip completed successfully!\n")

#main flow
while True:
    first = display_choices(["Login", "Register", "Exit"], "Welcome to Orange Line 🚆")
    if first == 1:
        current_user = login()
        break
    elif first == 2:
        register()
    else:
        sys.exit()

while True:
    main = display_choices(
        ["Home", "Plan a Trip", "Passes", "Points & Badges", "Logout"],
        "Main Menu"
    )

    if main == 1:
        home = display_choices(
            ["Check balance", "Load balance", "Pass in use", "Back"],
            "Home"
        )
        if home == 1:
            print(f"Balance: Rs {get_balance(current_user)}\n")
        elif home == 2:
            load_balance(current_user)
        elif home == 3:
            view_pass(current_user)

    elif main == 2:
        plan_trip(current_user)

    elif main == 3:
        p = display_choices(["View pass", "Buy pass", "Back"], "Passes")
        if p == 1:
            view_pass(current_user)
        elif p == 2:
            buy_pass(current_user)

    elif main == 4:
        pb = display_choices(["View points", "View badges", "Back"], "Points & Badges")
        if pb == 1:
            view_points(current_user)
        elif pb == 2:
            view_badges(current_user)

    else:
        print("Logged out.\n")
        break