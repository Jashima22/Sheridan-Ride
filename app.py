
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

    # If logged in but hasn't picked a role yet, send to Screen 2
    if "role" not in session:
        return redirect(url_for("choose_role"))

    if session["role"] == 1:
        # Driver Dashboard (Screen 3 bottom: "Nice to see you, Zheng / Post a new ride")
        return render_template("driver-home.html", name=session["name"])
    else:
        # Rider Dashboard (Screen 3 top: "Nice to see you, Ashley / Search rides")
        return render_template("rider-home.html", name=session["name"])

# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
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
            # User exists! Save identity in session and move to Screen 2 (Choose Role)
            session["user_id"] = user["user_id"]
            session["name"] = user["name"]
            session.pop("role", None)
            return redirect(url_for("choose_role"))
        else:
            return render_template("login.html", error="Invalid email or password")

    return render_template("login.html")

@app.route("/choose-role", methods=["GET", "POST"])
def choose_role():
    # Kick back to login if they haven't logged in yet
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        selected_role = int(request.form["role"])  # 1 = Driver, 0 = Rider
        session["role"] = selected_role

        # Optional: Also update their active role in the MySQL users table
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE `users` SET `role` = %s WHERE `user_id` = %s",
            (selected_role, session["user_id"]),
        )
        conn.commit()
        cursor.close()
        conn.close()

        # Navigate to respective dashboard
        return redirect(url_for("home"))

    return render_template("choose-role.html", name=session.get("name"))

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
    if request.method == "POST":
     
        start = request.form["start"]
        end = request.form["end"]
        date = request.form["date"]
        time = request.form["time"]
        seats = int(request.form["seats"])

        conn = get_db_connection()
        cursor = conn.cursor()
    
        cursor.execute('''
                    
        INSERT INTO `rides` 
    (`ride_id`, `driver_id`, `pickup_location`, `dropoff_location`, `ride_date`, `ride_time`, `total_seats`, `available_seats`, `price_per_seat`, `view_status`) 
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s);''', 
    (None, 2, start, end, date, time, seats, seats, 12, 0)
)
        conn.commit()
        ride_id = cursor.lastrowid
        print("NEW RIDE ID:", ride_id)
        cursor.close()
        conn.close()

    return render_template("driver-post-confirm.html",ride_id=ride_id, start=start, end=end, date=date, time=time, seats=seats)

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
    return redirect(url_for("home"))