// Publish the ride with AJAX when "Post ride" is clicked

var button = document.getElementById("post-button");
var message = document.getElementById("publish-message");

button.addEventListener("click", function () {
    var rideId = button.getAttribute("data-ride-id");

    fetch("/driver/publish-ride/" + rideId, { method: "POST" })
        .then(function (response) {
            return response.json();
        })
        .then(function (data) {
            if (data.status == "success") {
            window.location.href = "/driver/my-rides";
            } else {
                message.textContent = data.message;
            }
        })
        .catch(function () {
            message.textContent = "Something went wrong. Please try again.";
        });
});