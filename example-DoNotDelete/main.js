stops = [];
fetch("stops.json")
    .then(response => response.json())
    .then(data => {
        stops = data;
    })
    .catch(error => {
        console.error("Error fetching stops:", error);
    });

stopInput = document.getElementById("stopInput");

stopInput.addEventListener("input", function() {
    const inputValue = stopInput.value.toLowerCase();

    const  filteredStops = stops.filter(
        stop => stop.stopName.toLowerCase().includes(inputValue)
    );

    //clear output before adding new filtered stops
    const stopOutput = document.getElementById("stopOutput");
    stopOutput.innerHTML = "";

    //add divs to output for each filtered stop
    filteredStops.forEach(stop => {
        const stopElement = document.createElement("div");
        stopElement.textContent = stop.stopName;
        stopOutput.appendChild(stopElement);
    });
});