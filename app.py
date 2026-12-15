
import os
import pprint
import mysql.connector

from dotenv import load_dotenv
from flask import Flask, redirect, request, jsonify, render_template, url_for , session,render_template_string

load_dotenv()

app = Flask(__name__)
app.secret_key = "sheridan_ride_secret_key"

# Database connection
def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DB"),
        port=int(os.getenv("MYSQL_PORT"))
    )


@app.before_request
def load_user():
    print("SESSION DATA:")
    print(request.method, request.path)
    pprint.pprint(dict(session))
    print("END SESSION DATA")

# HOME
@app.route("/")
def home():
    if "user_id" not in session:
        return redirect(url_for("login"))
    if "role" not in session:
        return redirect(url_for("choose_role"))

    if session["role"] == 1:
        return render_template("driver-home.html", name=session["name"])
    return render_template("rider-home.html", name=session["name"])
# LOGIN
@app.route("/login", methods=["POST", "GET"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get("email")
    password = request.form.get("password")
    if not email or not password:
        return jsonify({"status": "error", "message": "Enter email and password"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM `users` WHERE `email` = %s AND `password` = %s",
        (email, password),
    )
    user = cursor.fetchone()

    if not user:
        cursor.close()
        conn.close()
        return jsonify({"status": "error", "message": "Invalid email or password"}), 401

    cursor.execute("UPDATE `users` SET `role` = NULL WHERE `user_id` = %s", (user["user_id"],))
    conn.commit()

    cursor.close()
    conn.close()

    session.clear()
    session["user_id"] = user["user_id"]
    session["name"] = user["name"]

    return jsonify({"status": "success", "message": "Logged in"})


@app.route("/choose-role", methods=["GET", "POST"])
def choose_role():
    if "user_id" not in session:
        if request.method == "GET":
            return redirect(url_for("login"))
        return jsonify({"status": "error", "message": "Not logged in"}), 401

    if request.method == "GET":
        return render_template("choose-role.html", name=session["name"])

    role = request.form.get("role", type=int)
    if role not in (1, 2):
        return jsonify({"status": "error", "message": "Please choose Rider or Driver"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE `users` SET `role` = %s WHERE `user_id` = %s",
                   (role, session["user_id"]))
    conn.commit()
    cursor.close()
    conn.close()

    session["role"] = role
    return jsonify({"status": "success", "role": role, "redirect": url_for("home")})
# PASSENGER ROUTES

@app.route("/passenger/available-rides")
def p_available_rides():
    return "Passenger - Available Rides"

@app.route("/passenger/search_rides", methods=["GET"])
def p_search_rides():
    return "Passenger - Search Rides"

@app.route("/passenger/ride/<int:ride_id>")
def p_ride_details(ride_id):
    return f"Passenger - Ride Details: {ride_id}"


@app.route("/passenger/book-ride/<int:ride_id>", methods=["POST"])
def p_book_ride(ride_id):
    return f"Booking Ride: {ride_id}"


@app.route("/passenger/confirmed-rides")
def p_confirmed_rides():
    return "Passenger - Confirmed Rides"


# DRIVER ROUTES
# Paste into app.py, under "# DRIVER ROUTES"

def driver_page(template):
    if session.get("role") != 1:
        return redirect(url_for("home"))   # home() handles login / choose role
    return render_template(template, name=session["name"])


@app.route("/driver/post-ride", methods=["GET"])
def d_post_ride_page():
    return driver_page("driver-post.html")


@app.route("/driver/my-rides")
def d_my_rides_page():
    return driver_page("driver-activity-posted.html")


@app.route("/driver/ride/<int:ride_id>")
def d_ride_page(ride_id):
    return driver_page("driver-post-detail.html")


@app.route("/find")
def find_page():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("rider-search-results.html", name=session["name"])

    # Paste into app.py, under "# DRIVER ROUTES"

@app.route("/driver/post-confirm/<int:ride_id>")
def d_post_confirm_page(ride_id):
    if session.get("role") != 1:
        return redirect(url_for("home"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT r.date, r.time, r.total_seats, r.price_per_seat,
               s1.stopName AS start_name, s2.stopName AS end_name
        FROM `rides` r
        JOIN `stops` s1 ON r.start_ride = s1.stopId
        JOIN `stops` s2 ON r.stop_ride = s2.stopId
        WHERE r.ride_id = %s AND r.driver_id = %s
    """, (ride_id, session["user_id"]))
    ride = cursor.fetchone()
    cursor.close()
    conn.close()

    if ride is None:
        return redirect(url_for("d_post_ride_page"))

    return render_template(
        "driver-post-confirm.html",
        name=session["name"],
        ride_id=ride_id,
        date=ride["date"],
        time=str(ride["time"])[:-3],
        seats=ride["total_seats"],
        price=ride["price_per_seat"],
        start=ride["start_name"],
        end=ride["end_name"],
    )

# In app.py, REPLACE your old p_search_rides() with this

@app.route("/passenger/search_rides")
def p_search_rides():
    if "user_id" not in session:
        return jsonify({"status": "error", "message": "Login required"}), 401

    start = request.args.get("start")
    end = request.args.get("end")
    date = request.args.get("date")
    time = request.args.get("time")

    sql = """
        SELECT r.ride_id, r.date, r.time, r.available_seats, r.price_per_seat,
               s1.stopName AS start_name, s2.stopName AS end_name,
               u.name AS driver_name
        FROM `rides` r
        JOIN `stops` s1 ON r.start_ride = s1.stopId
        JOIN `stops` s2 ON r.stop_ride = s2.stopId
        JOIN `users` u ON r.driver_id = u.user_id
        WHERE r.view_status = 1 AND r.available_seats > 0 AND r.date >= CURDATE()
    """
    values = []

    # only filter by the boxes the rider filled in
    if start:
        sql += " AND s1.stopName = %s"
        values.append(start)
    if end:
        sql += " AND s2.stopName = %s"
        values.append(end)
    if date:
        sql += " AND r.date = %s"
        values.append(date)
    if time:
        sql += " AND r.time >= %s"
        values.append(time)

    sql += " ORDER BY r.date, r.time"

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(sql, values)
    rides = cursor.fetchall()
    cursor.close()
    conn.close()

    for r in rides:
        r["date"] = str(r["date"])
        r["time"] = str(r["time"])
    return jsonify({"status": "success", "rides": rides})


@app.route("/driver/post-ride", methods=["POST"])
def d_post_rides():
    if "user_id" not in session:
        return jsonify({"status": "error", "message": "Login required"}), 401
    if session.get("role") != 1:
        return jsonify({"status": "error", "message": "Driver role required"}), 403

    start = request.form.get("start", type=int)   # stopId
    end = request.form.get("end", type=int)       # stopId
    date = request.form.get("date")
    time = request.form.get("time")
    seats = request.form.get("seats", type=int)
    price = request.form.get("price", type=float)

    if not all([start, end, date, time]) or not seats or seats < 1:
        return jsonify({"status": "error", "message": "start, end (stopIds), date, time, seats (>=1) required"}), 400
    if start == end:
        return jsonify({"status": "error", "message": "start and end must be different stops"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM `stops` WHERE `stopId` IN (%s, %s)", (start, end))
    if cursor.fetchone()[0] != 2:
        cursor.close()
        conn.close()
        return jsonify({"status": "error", "message": "Unknown stopId"}), 400

    cursor.execute("""
        INSERT INTO `rides`
        (`driver_id`, `start_ride`, `stop_ride`, `date`, `time`,
         `total_seats`, `available_seats`, `price_per_seat`, `view_status`)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 0)
    """, (session["user_id"], start, end, date, time, seats, seats, price))
    conn.commit()
    ride_id = cursor.lastrowid
    cursor.close()
    conn.close()

    return jsonify({"status": "success", "message": "Ride confirmed (private)", "ride_id": ride_id, "view_status": 0})

@app.route("/driver/publish-ride/<int:ride_id>", methods=["POST"])
def d_publish_ride(ride_id):
    if "user_id" not in session:
        return jsonify({"status": "error", "message": "Login required"}), 401
    if session.get("role") != 1:
        return jsonify({"status": "error", "message": "Driver role required"}), 403

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE `rides` SET `view_status` = 1 WHERE `ride_id` = %s AND `driver_id` = %s",
        (ride_id, session["user_id"]),
    )
    conn.commit()
    updated = cursor.rowcount
    cursor.close()
    conn.close()

    if updated == 0:
        return jsonify({"status": "error", "message": "Ride not found, not yours, or already posted"}), 404
    return jsonify({"status": "success", "message": "Your ride is posted", "ride_id": ride_id, "view_status": 1})


@app.route("/driver/cancel-ride/<int:ride_id>", methods=["POST"])
def d_cancel_ride(ride_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM `rides` WHERE `ride_id` = %s AND `driver_id` = %s",
                   (ride_id, session.get("user_id")))
    conn.commit()
    deleted = cursor.rowcount
    cursor.close()
    conn.close()
    return jsonify({"status": "success" if deleted else "error", "deleted": deleted})

@app.route("/driver/activity")
def d_activity():
    if "user_id" not in session:
        return jsonify({"status": "error", "message": "Login required"}), 401
    if session.get("role") != 1:
        return jsonify({"status": "error", "message": "Driver role required"}), 403

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT r.ride_id, r.date, r.time, r.total_seats, r.available_seats,
               r.price_per_seat, r.view_status,
               s1.stopName AS start_name, s2.stopName AS end_name
        FROM `rides` r
        JOIN `stops` s1 ON r.start_ride = s1.stopId
        JOIN `stops` s2 ON r.stop_ride = s2.stopId
        WHERE r.driver_id = %s AND r.view_status = 1
        ORDER BY r.date, r.time
    """, (session["user_id"],))
    rides = cursor.fetchall()
    cursor.close()
    conn.close()

    for r in rides:
        r["date"] = str(r["date"])
        r["time"] = str(r["time"])
    return jsonify({"status": "success", "rides": rides})

@app.route("/users")
def get_users():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(users)

@app.route("/stops")
def get_stops():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM stops")
    stops = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(stops)

@app.route("/logout")
def logout():
    session.clear()
    return jsonify({"status": "logged_out", "message": "Session cleared"})