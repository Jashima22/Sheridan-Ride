
import os
import mysql.connector

from dotenv import load_dotenv
from flask import Flask, redirect, request, jsonify, render_template, url_for

load_dotenv()

app = Flask(__name__)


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
    isLoggedIn = True  # Replace with actual login check
    isDriver = True  # Replace with actual driver check

    if (isLoggedIn and isDriver):
        return render_template("post-ride.html")
    elif (isLoggedIn and not isDriver):
        return render_template("home.html")
    else:
        return render_template("login.html")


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

    return render_template("post-ride-details.html",ride_id=ride_id, start=start, end=end, date=date, time=time, seats=seats)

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

    return render_template("post-ride-view.html", ride=ride)



@app.route("/driver/cancel-ride/<int:ride_id>")
def d_cancel_ride(ride_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM `ride_bookings` WHERE `ride_id` = %s", (ride_id,))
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
