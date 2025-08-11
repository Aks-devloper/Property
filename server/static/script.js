document.getElementById("predictionForm").addEventListener("submit", function (e) {
    e.preventDefault(); // Prevent page reload

    let location = document.getElementById("location").value;
    let sqft = document.getElementById("sqft").value;
    let bhk = document.getElementById("bhk").value;
    let bath = document.getElementById("bath").value;

    fetch("/predict", {
        method: "POST",
        body: JSON.stringify({ location, sqft, bhk, bath }),
        headers: { "Content-Type": "application/json" }
    })
    .then(response => response.json())
    .then(data => {
        let priceDiv = document.getElementById("priceResult");
        priceDiv.style.display = "block";  // Show only when prediction is available
        if (data.price< 0) {
            priceDiv.innerHTML = `Predicted Price:Invalid Input`;
        }
        else {
            priceDiv.innerHTML = `Predicted Price: ₹${data.price} Lakhs`;
        }
    })
    .catch(error => console.error("Error:", error));
});
