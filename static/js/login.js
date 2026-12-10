
document.getElementById("loginForm").addEventListener("submit", async function(e) {

    e.preventDefault();

    let form = e.target;
    let errorBox = document.getElementById("error");

    try {

        let response = await fetch("/login", {
            method: "POST",
            body: new FormData(form)
        });

        let data = await response.json();

        if (data.status === "success") {
            window.location.href = "/choose-role";
        } 
        else {
            errorBox.textContent = data.message;
        }

    } 
    catch (error) {
        console.log(error);
        errorBox.textContent = "An error occurred. Please try again later.";
    }

});
