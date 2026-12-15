// Show the rider's booked ride and let them cancel it

var message = document.getElementById("activity-message");
var bookingId = new URLSearchParams(window.location.search).get("booking");

function showBooking(ride) {
    var time = ride.time.slice(0, -3);

    document.getElementById("ride-time").textContent = time;
    document.getElementById("start-time").textContent = time;
    document.getElementById("ride-date").textContent = ride.date;
    document.getElementById("ride-start").textContent = ride.start_name;
    document.getElementById("ride-end").textContent = ride.end_name;
    document.getElementById("ride-seats").textContent = ride.seats_booked + " seat";
    document.getElementById("driver-name").textContent = ride.driver_name;
    document.getElementById("other-riders").textContent = "You + " + ride.other_riders + " Sheridan riders";

    document.getElementById("booking").style.display = "";
    message.textContent = "";
}

// one card for each booked ride
function addCard(ride) {
    var card = document.getElementById("trip-template").content.cloneNode(true);

    card.querySelector(".trip-time").textContent = ride.time.slice(0, -3);
    card.querySelector(".trips-card-date").textContent = ride.date;
    card.querySelector(".trip-start").textContent = ride.start_name;
    card.querySelector(".trip-end").textContent = ride.end_name;
    card.querySelector(".btn").href = "/rider/activity?booking=" + ride.booking_id;

    document.getElementById("trips-list").appendChild(card);
}

function showList(rides) {
    message.textContent = "";

    if (rides.length == 0) {
        message.textContent = "No upcoming trips.";
    }

    for (var i = 0; i < rides.length; i++) {
        addCard(rides[i]);
    }

    document.getElementById("trips").style.display = "";
}

if (window.location.search == "?cancelled=1") {
    document.getElementById("toast").style.display = "";
}

fetch("/passenger/confirmed-rides")
    .then(function (response) {
        return response.json();
    })
    .then(function (data) {
        // if the url has ?booking=, show that one ride
        for (var i = 0; i < data.rides.length; i++) {
            if (data.rides[i].booking_id == bookingId) {
                showBooking(data.rides[i]);
                return;
            }
        }
        showList(data.rides);
    })
    .catch(function () {
        message.textContent = "Could not load your rides.";
    });

document.getElementById("cancel-button").onclick = function () {
    fetch("/passenger/cancel-booking/" + bookingId, { method: "POST" })
        .then(function (response) {
            if (response.ok) {
                window.location.href = "/rider/activity?cancelled=1";
            } else {
                message.textContent = "Cancel failed, error " + response.status;
                window.location.hash = "";   // close the popup
            }
        });
    return false;
};