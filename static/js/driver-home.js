// Show the driver's next ride on the home page

var card = document.getElementById("upcoming-card");
var message = document.getElementById("upcoming-status");

// Put one ride into the card
function showRide(ride) {
    var booked = ride.total_seats - ride.available_seats;

    // time comes as "8:00:00", so remove the seconds
    var time = ride.time.slice(0, -3);

    document.getElementById("upcoming-when").textContent = time;
    document.getElementById("upcoming-date").textContent = ride.date;
    document.getElementById("upcoming-start").textContent = ride.start_name;
    document.getElementById("upcoming-end").textContent = ride.end_name;
    document.getElementById("upcoming-booked").textContent = booked + " seats booked";
    document.getElementById("upcoming-link").href = "/driver/ride/" + ride.ride_id;

    message.textContent = "";
    card.style.display = "";
}

// Find the first ride that is today or later
function findNextRide(rides) {
    // today as "2026-12-14" (the en-CA format matches the database)
    var today = new Date().toLocaleDateString("en-CA");

    for (var i = 0; i < rides.length; i++) {
        if (rides[i].date >= today) {
            return rides[i];
        }
    }
    return null;
}

// AJAX: ask Flask for my rides
function loadRide() {
    fetch("/driver/activity")
        .then(function (response) {
            return response.json();
        })
        .then(function (data) {
            if (data.status != "success") {
                window.location.href = "/";
                return;
            }

            var ride = findNextRide(data.rides);

            if (ride == null) {
                message.textContent = "No upcoming rides yet.";
            } else {
                showRide(ride);
            }
        })
        .catch(function () {
            message.textContent = "Could not load your ride.";
        });
}

loadRide();