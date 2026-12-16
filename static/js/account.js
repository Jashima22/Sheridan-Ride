// Log out with AJAX

document.getElementById("logout-button").onclick = function () {
    fetch("/logout")
        .then(function (response) {
            return response.json();
        })
        .then(function () {
            // session is cleared, go to the login page
            window.location.href = "/login";
        });
};