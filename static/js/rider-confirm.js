// Seat stepper and booking

var button = document.getElementById("book-button");
var message = document.getElementById("book-message");
var buttons = document.querySelectorAll(".circle-btn");
var seats = 1;

function showSeats() {
    var total = seats * Number(button.dataset.price);

    document.querySelector(".stepper-number").textContent = seats;
    button.textContent = "Confirm · $" + total;
}

buttons[0].onclick = function () {   // minus
    if (seats > 1) {
        seats = seats - 1;
        showSeats();
    }
};

buttons[1].onclick = function () {   // plus
    if (seats < Number(button.dataset.available)) {
        seats = seats + 1;
        showSeats();
    }
};

// AJAX: book the ride
button.onclick = function () {
    button.disabled = true;   // stop double booking

    var formData = new FormData();
    formData.append("seats", seats);

    fetch("/passenger/book-ride/" + button.dataset.rideId, { method: "POST", body: formData })
        .then(function (response) {
            return response.json();
        })
        .then(function (data) {
            if (data.status == "success") {
                window.location.href = "/rider/booked/" + data.booking_id;
            } else {
                message.textContent = data.message;
                button.disabled = false;
            }
        })
        .catch(function () {
            message.textContent = "Could not book this ride.";
            button.disabled = false;
        });
};