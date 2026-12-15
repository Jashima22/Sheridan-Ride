// Show the rides that match the rider's search

var list = document.getElementById("ride-list");
var title = document.getElementById("search-title");

// read what the rider typed, from the url
var search = new URLSearchParams(window.location.search);

document.getElementById("summary-start").textContent = search.get("start") || "Any start";
document.getElementById("summary-end").textContent = search.get("end") || "Any end";
document.getElementById("summary-time").textContent = search.get("time") || "Any time";
document.getElementById("summary-date").textContent = search.get("date") || "Any date";

function addCard(ride) {
    var card = document.getElementById("ride-template").content.cloneNode(true);

    card.querySelector(".ride-time").textContent = ride.time.slice(0, -3);
    card.querySelector(".ride-date").textContent = ride.date;
    card.querySelector(".ride-start").textContent = ride.start_name;
    card.querySelector(".ride-end").textContent = ride.end_name;
    card.querySelector(".ride-info").textContent =
        ride.driver_name + " · " + ride.available_seats + " seats · $" + ride.price_per_seat;
    card.querySelector(".btn").href = "/passenger/ride/" + ride.ride_id;

    list.appendChild(card);
}

// AJAX: ask Flask for matching rides
fetch("/passenger/search_rides" + window.location.search)
    .then(function (response) {
        return response.json();
    })
    .then(function (data) {
        title.textContent = data.rides.length + " rides available";

        for (var i = 0; i < data.rides.length; i++) {
            addCard(data.rides[i]);
        }
    })
    .catch(function () {
        title.textContent = "Could not load rides.";
    });