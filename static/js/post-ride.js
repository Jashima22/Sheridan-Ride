// Send the new ride to Flask with AJAX

var form = document.getElementById("post-form");
var message = document.getElementById("post-message");

// Turn a stop name into its stopId
function findStopId(stops, name) {
    for (var i = 0; i < stops.length; i++) {
        if (stops[i].stopName.toLowerCase() == name.trim().toLowerCase()) {
            return stops[i].stopId;
        }
    }
    return null;
}

form.addEventListener("submit", function (event) {
    // stop the page from reloading
    event.preventDefault();

    fetch("/stops")
        .then(function (response) {
            return response.json();
        })
        .then(function (stops) {
            var startId = findStopId(stops, document.getElementById("startInput").value);
            var endId = findStopId(stops, document.getElementById("endInput").value);

            if (startId == null || endId == null) {
                message.textContent = "Please pick a start and end stop from the list.";
                return;
            }

            // same form data, but with ids instead of names
            var formData = new FormData(form);
            formData.set("start", startId);
            formData.set("end", endId);

            return fetch("/driver/post-ride", { method: "POST", body: formData })
                .then(function (response) {
                    return response.json();
                })
                .then(function (data) {
                    if (data.status == "success") {
                        // go to the confirm page for this ride
                        window.location.href = "/driver/post-confirm/" + data.ride_id;
                    } else {
                        message.textContent = data.message;
                    }
                });
        })
        .catch(function () {
            message.textContent = "Something went wrong. Please try again.";
        });
});