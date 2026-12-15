var seats = 1;
var buttons = document.querySelectorAll(".circle-btn");

function showSeats() {
    document.querySelector(".stepper-number").textContent = seats;
    document.getElementById("seats-input").value = seats;
}

buttons[0].onclick = function () {   // minus
    if (seats > 1) {
        seats = seats - 1;
        showSeats();
    }
};

buttons[1].onclick = function () {   // plus
    if (seats < 4) {
        seats = seats + 1;
        showSeats();
    }
};