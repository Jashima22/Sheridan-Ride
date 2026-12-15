// Show all of the driver's posted rides

var list = document.getElementById("trips-list");
var message = document.getElementById("trips-message");

// show "Your ride is posted" after posting
if (window.location.search == "?posted=1") {
    document.getElementById("toast").style.display = "";
}

function addCard(ride) {
    var template = document.getElementById("trip-template");
    var card = template.content.cloneNode(true);
    var booked = ride.total_seats - ride.available_seats;

    card.querySelector(".trip-time").textContent = ride.time.slice(0, -3);
    card.querySelector(".trips-card-date").textContent = ride.date;
    card.querySelector(".trip-start").textContent = ride.start_name;
    card.querySelector(".trip-end").textContent = ride.end_name;
    card.querySelector(".trips-tag").textContent = booked + " seats booked";
    card.querySelector(".btn").href = "/driver/ride/" + ride.ride_id;

    list.appendChild(card);
}

fetch("/driver/activity")
    .then(function (response) {
        return response.json();
    })
    .then(function (data) {
        if (data.status != "success") {
            window.location.href = "/";
            return;
        }

        if (data.rides.length == 0) {
            message.textContent = "No rides posted yet.";
            return;
        }

        message.textContent = "";
        for (var i = 0; i < data.rides.length; i++) {
            addCard(data.rides[i]);
        }
    })
    .catch(function () {
        message.textContent = "Could not load your rides.";
    });