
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
        return jsonify({
            "status": "success",
            "navigated_to": "driver-home",
            "user_id": session["user_id"],
            "name": session["name"],
            "role": 1
        })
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
        return render_template("login.html")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM `users` WHERE `email` = %s AND `password` = %s",
        (email, password),
    )
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if user:
        session["user_id"] = user["user_id"]
        session["name"] = user["name"]
       
        return jsonify({
            "status": "success",
            "message": "Logged in successfully, navigated to choose-role",
            "user_id": user["user_id"],
            "name": user["name"],
        })
    return jsonify({"screen": "login", "status": "error", "message": "Invalid email or password"}), 401 


@app.route("/choose-role", methods=["GET", "POST"])
def choose_role():
    if "user_id" not in session:
        return jsonify({"status": "error", "message": "Not logged in"}), 401

    if request.method == "GET":
        return render_template("choose-role.html", name=session["name"])

    role = request.form.get("role", type=int)
    if role not in (1, 2):
        return jsonify({"status": "error", "message": "role must be 1 (Driver) or 2 (Rider)"}), 400

    session["role"] = role

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE `users` SET `role` = %s WHERE `user_id` = %s", (role, session["user_id"]))
    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({
        "status": "success",
        "role": role,
        "navigated_to": "driver-home" if role == 1 else "rider-home",
    })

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