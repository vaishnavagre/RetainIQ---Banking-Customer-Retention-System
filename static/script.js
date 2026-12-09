
const form = document.getElementById("customerForm");

const resultSection = document.getElementById("resultSection");
const errorMessage = document.getElementById("errorMessage");
const predictBtn = document.getElementById("predictBtn");


form.addEventListener("submit", async function(event) {

    event.preventDefault();

    errorMessage.classList.add("hidden");
    resultSection.classList.add("hidden");

    predictBtn.disabled = true;
    predictBtn.innerText = "Analyzing Customer...";

    // Collect customer information

    const customerData = {

        CreditScore: Number(document.getElementById("CreditScore").value),

        Geography: document.getElementById("Geography").value,

        Gender: document.getElementById("Gender").value,

        Age: Number(document.getElementById("Age").value),

        Tenure: Number(document.getElementById("Tenure").value),

        Balance: Number(document.getElementById("Balance").value),

        NumOfProducts: Number(document.getElementById("NumOfProducts").value),

        HasCrCard: Number(document.getElementById("HasCrCard").value),

        IsActiveMember: Number(document.getElementById("IsActiveMember").value),

        EstimatedSalary: Number(document.getElementById("EstimatedSalary").value)

    };


    try {

        // Send data to Flask

        const response = await fetch("/predict", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(customerData)

        });


        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Prediction failed");
        }


        // Display prediction results

        document.getElementById("churnProbability").innerText =
            result.churn_probability + "%";

        document.getElementById("retentionProbability").innerText =
            result.retention_probability + "%";

        document.getElementById("riskLevel").innerText =
            result.risk;


        // Display prediction message

        const predictionText =
            document.getElementById("predictionText");

        if (result.prediction === 1) {

            predictionText.innerText =
                "This customer is predicted to churn. Immediate retention attention is recommended.";

        } else {

            predictionText.innerText =
                "This customer is predicted to stay with the bank. Continue regular engagement.";

        }


        // Display risk color

        const riskElement = document.getElementById("riskLevel");

        if (result.risk === "High") {
            riskElement.style.color = "#dc2626";
        }
        else if (result.risk === "Medium") {
            riskElement.style.color = "#d97706";
        }
        else {
            riskElement.style.color = "#16a34a";
        }


        // Display recommendations

        const recommendationList =
            document.getElementById("recommendations");

        recommendationList.innerHTML = "";

        result.recommendations.forEach(function(item) {

            const li = document.createElement("li");

            li.textContent = item;

            recommendationList.appendChild(li);

        });


        // Show results

        resultSection.classList.remove("hidden");

        resultSection.scrollIntoView({
            behavior: "smooth"
        });


    } catch (error) {

        errorMessage.innerText = error.message;

        errorMessage.classList.remove("hidden");

    }

    finally {

        predictBtn.disabled = false;

        predictBtn.innerText = "Predict Customer Churn";

    }

});
