// Show one ride and let the driver cancel it

// the url looks like /driver/ride/16, so the last part is the id
var rideId = window.location.pathname.split("/").pop();
var message = document.getElementById("detail-message");

function showRide(ride) {
    var time = ride.time.slice(0, -3);

    document.getElementById("ride-time").textContent = time;
    document.getElementById("start-time").textContent = time;
    document.getElementById("ride-date").textContent = ride.date;
    document.getElementById("ride-seats").textContent = ride.total_seats + " seat · $" + ride.price_per_seat + " each";
    // document.getElementById("ride-booked").textContent = (ride.total_seats - ride.available_seats) + " seats booked";
    document.getElementById("ride-start").textContent = ride.start_name;
    document.getElementById("ride-end").textContent = ride.end_name;
}

fetch("/driver/activity")
    .then(function (response) {
        return response.json();
    })
    .then(function (data) {
        for (var i = 0; i < data.rides.length; i++) {
            if (data.rides[i].ride_id == rideId) {
                showRide(data.rides[i]);
                return;
            }
        }
        document.getElementById("ride-time").textContent = "Ride not found";
    })
    .catch(function () {
        message.textContent = "Could not load this ride.";
    });

document.getElementById("cancel-button").onclick = function () {
    fetch("/driver/cancel-ride/" + rideId, { method: "POST" })
        .then(function () {
            window.location.href = "/driver/my-rides";
        });
};
