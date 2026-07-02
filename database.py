import pyodbc

SERVER = "fareeha-fatima\\SQLEXPRESS"
DATABASE = "OrangeLining"

def get_connection():
    conn = pyodbc.connect(
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={SERVER};"
        f"DATABASE={DATABASE};"
        f"Trusted_Connection=yes;"
    )
    return conn

def init_db():
    # First connect without a database to create it if it doesn't exist
    conn = pyodbc.connect(
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={SERVER};"
        f"Trusted_Connection=yes;"
    )
    conn.autocommit = True
    cursor = conn.cursor()
    cursor.execute("IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'OrangeLining') CREATE DATABASE OrangeLining")
    conn.close()

    # Now connect to OrangeLining and create tables
    conn = get_connection()
    conn.autocommit = True
    cursor = conn.cursor()

    cursor.execute("""
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='users' AND xtype='U')
        CREATE TABLE users (
            username NVARCHAR(100) PRIMARY KEY,
            password NVARCHAR(100) NOT NULL,
            balance INT DEFAULT 0,
            points INT DEFAULT 0,
            badge NVARCHAR(50) DEFAULT NULL,
            active_pass NVARCHAR(50) DEFAULT NULL,
            trip_count INT DEFAULT 0
        )
    """)

    cursor.execute("""
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='trips' AND xtype='U')
        CREATE TABLE trips (
            id INT IDENTITY(1,1) PRIMARY KEY,
            username NVARCHAR(100) NOT NULL,
            start_station NVARCHAR(100) NOT NULL,
            end_station NVARCHAR(100) NOT NULL,
            fare INT NOT NULL,
            payment_method NVARCHAR(50) NOT NULL,
            timestamp DATETIME DEFAULT GETDATE(),
            FOREIGN KEY (username) REFERENCES users(username)
        )
    """)

    cursor.execute("""
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='stations_visited' AND xtype='U')
        CREATE TABLE stations_visited (
            username NVARCHAR(100) NOT NULL,
            station NVARCHAR(100) NOT NULL,
            PRIMARY KEY (username, station),
            FOREIGN KEY (username) REFERENCES users(username)
        )
    """)

    conn.close()

# ── USER ──
def register_user(username, password):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        conn.close()
        return True
    except:
        return False

def login_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
    user = cursor.fetchone()
    conn.close()
    return user is not None

def user_exists(username):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM users WHERE username = ?", (username,))
    result = cursor.fetchone()
    conn.close()
    return result is not None

# ── BALANCE ──
def get_balance(username):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT balance FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else 0

def load_balance(username, amount):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET balance = balance + ? WHERE username = ?", (amount, username))
    conn.commit()
    conn.close()

def deduct_balance(username, amount):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET balance = balance - ? WHERE username = ?", (amount, username))
    conn.commit()
    conn.close()

# ── PASSES ──
def get_pass(username):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT active_pass FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None

def set_pass(username, pass_name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET active_pass = ? WHERE username = ?", (pass_name, username))
    conn.commit()
    conn.close()

# ── POINTS ──
def get_points(username):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT points FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else 0

def add_points(username, stations_count):
    pts = 2 if stations_count <= 3 else 4 if stations_count <= 6 else 6
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET points = points + ? WHERE username = ?", (pts, username))
    conn.commit()
    conn.close()

def deduct_points(username, amount):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET points = points - ? WHERE username = ?", (amount, username))
    conn.commit()
    conn.close()

# ── BADGES ──
def get_badge(username):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT badge FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None

def check_and_award_badge(username):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT badge, trip_count FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()

    if row[0]:
        conn.close()
        return None

    cursor.execute("SELECT COUNT(DISTINCT station) FROM stations_visited WHERE username = ?", (username,))
    unique_stations = cursor.fetchone()[0]

    badge = None
    if row[1] >= 10:
        badge = "Frequent Rider"
    elif unique_stations >= 10:
        badge = "Explorer"

    if badge:
        cursor.execute("UPDATE users SET badge = ? WHERE username = ?", (badge, username))
        conn.commit()

    conn.close()
    return badge

# ── TRIPS ──
def add_trip(username, start_station, end_station, fare, payment_method):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO trips (username, start_station, end_station, fare, payment_method)
        VALUES (?, ?, ?, ?, ?)
    """, (username, start_station, end_station, fare, payment_method))
    cursor.execute("UPDATE users SET trip_count = trip_count + 1 WHERE username = ?", (username,))
    conn.commit()
    conn.close()

def add_station_visit(username, station):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        IF NOT EXISTS (SELECT 1 FROM stations_visited WHERE username = ? AND station = ?)
        INSERT INTO stations_visited (username, station) VALUES (?, ?)
    """, (username, station, username, station))
    conn.commit()
    conn.close()