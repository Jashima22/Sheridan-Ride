stops = [];
fetch("/static/data/stops.json")
    .then(response => response.json())
    .then(data => {
        stops = data;
    })
    .catch(error => {
        console.error("Error fetching stops:", error);
    });

// Same code as the teacher's example, put in a function
// so it works for both Start and End
function stopSearch(inputId, outputId) {
    const stopInput = document.getElementById(inputId);

    stopInput.addEventListener("input", function() {
        const inputValue = stopInput.value.toLowerCase();

        const filteredStops = stops.filter(
            stop => stop.stopName.toLowerCase().includes(inputValue)
        );

        //clear output before adding new filtered stops
        const stopOutput = document.getElementById(outputId);
        stopOutput.innerHTML = "";

        //add divs to output for each filtered stop
        filteredStops.forEach(stop => {
            const stopElement = document.createElement("div");
            stopElement.textContent = stop.stopName;

            //click a stop: put its name in the input and close the list
            stopElement.addEventListener("click", function() {
                stopInput.value = stop.stopName;
                stopOutput.innerHTML = "";
            });

            stopOutput.appendChild(stopElement);
        });
    });
}

stopSearch("startInput", "startOutput");
stopSearch("endInput", "endOutput");
