
import os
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
 else:
        return jsonify({
            "status": "success",
            "navigated_to": "rider-home",
            "user_id": session["user_id"],
            "name": session["name"],
            "role": 2
        })
# LOGIN
@app.route("/login", methods=["POST","GET"])
def login():
        email = request.form["email"]
        password = request.form["password"]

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
            session.pop("role", None)
            return jsonify({
            "status": "success",
            "message": "Logged in successfully, navigated to choose-role",
            "user_id": user["user_id"],
            "name": user["name"],
          
        })
        else:
            return  jsonify({
            "screen": "login",
            "status": "error",
            "message": "Invalid email or password"
        }), 401

    

@app.route("/choose-role", methods=["GET", "POST"])
def choose_role():
   
    if "user_id" not in session:
        return redirect(url_for("login"))
        

    if request.method == "POST":
        selected_role = int(request.form["role"])  # 1 = Driver, 2 = Rider
        session["role"] = selected_role

        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE `users` SET `role` = %s WHERE `user_id` = %s",
            (selected_role, session["user_id"]),
        )
        conn.commit()
        cursor.close()
        conn.close()

      
        return redirect(url_for("home"))
    return jsonify({
        "status": "awaiting_role",
        "user_id": session["user_id"],
        "name": session["name"]
    })
  
# PASSENGER ROUTES

@app.route("/passenger/available-rides")
def p_available_rides():
    return "Passenger - Available Rides"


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

    start = request.form["start"]
    end = request.form["end"]
    date = request.form["date"]
    time = request.form["time"]
    seats = int(request.form["seats"])
    price = float(request.form.get("price", 12))
    driver_id = session["user_id"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO `rides` 
        (`driver_id`, `pickup_location`, `dropoff_location`, `ride_date`, `ride_time`, `total_seats`, `available_seats`, `price_per_seat`, `view_status`) 
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (driver_id, start, end, date, time, seats, seats, price, 0))

    conn.commit()
    ride_id = cursor.lastrowid
    cursor.close()
    conn.close()

    return jsonify({
        "status": "success",
        "message": "Ride created as private (view_status = 0)",
        "ride_id": ride_id,
        "driver_id": driver_id,
        "start": start,
        "end": end,
        "date": date,
        "time": time,
        "seats": seats,
        "price_per_seat": price
    })
@app.route("/driver/publish-ride/<int:ride_id>")
def d_publish_ride(ride_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Change view_status 0 to 1
    cursor.execute(
        "UPDATE `rides` SET `view_status` = 1 WHERE `ride_id` = %s",
        (ride_id,),
    )
    conn.commit()

    # Fetch the ride details
    cursor.execute("SELECT * FROM `rides` WHERE `ride_id` = %s", (ride_id,))
    ride = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template("driver-activity-posted.html", ride=ride)



@app.route("/driver/cancel-ride/<int:ride_id>")
def d_cancel_ride(ride_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM `rides` WHERE `ride_id` = %s", (ride_id,))
    conn.commit()

    cursor.close()
    conn.close()

    return redirect(url_for("home"))

@app.route("/driver/ride/<int:ride_id>")
def d_ride_details(ride_id):
    return f"Driver - Ride Details: {ride_id}"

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