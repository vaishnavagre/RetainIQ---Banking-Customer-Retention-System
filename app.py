
from flask import Flask, render_template, request, jsonify
import pandas as pd
import joblib
import os

app = Flask(__name__)


# =====================================
# 1. LOAD TRAINED ML MODEL
# =====================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(
    BASE_DIR,
    "best_bank_churn_model.pkl"
)

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(
        f"Trained model not found at: {MODEL_PATH}"
    )

model = joblib.load(MODEL_PATH)

print("ML Model loaded successfully!")


# =====================================
# 2. HOME PAGE
# =====================================

@app.route("/")
def home():

    return render_template("index.html")


# =====================================
# 3. RETENTION RECOMMENDATIONS
# =====================================

def get_recommendations(customer):

    recommendations = []

    if customer["IsActiveMember"] == 0:
        recommendations.append(
            "Offer special benefits to encourage account activity."
        )

    if customer["NumOfProducts"] == 1:
        recommendations.append(
            "Suggest suitable additional banking products."
        )

    if customer["Age"] > 45:
        recommendations.append(
            "Provide personalised banking and loyalty benefits."
        )

    if customer["Balance"] > 100000:
        recommendations.append(
            "Offer premium banking services and relationship management."
        )

    if customer["Geography"] == "Germany":
        recommendations.append(
            "Review regional customer satisfaction and service preferences."
        )

    if customer["Tenure"] < 2:
        recommendations.append(
            "Provide onboarding assistance and welcome benefits."
        )

    if not recommendations:
        recommendations.append(
            "Maintain regular engagement and provide personalised banking offers."
        )

    return recommendations


# =====================================
# 4. CUSTOMER CHURN PREDICTION
# =====================================

@app.route("/predict", methods=["POST"])
def predict():

    try:

        # Receive frontend data
        data = request.get_json()

        if not data:
            return jsonify({
                "error": "No customer information received."
            }), 400


        # Collect customer information
        customer = {

            "CreditScore": float(data["CreditScore"]),

            "Geography": str(data["Geography"]),

            "Gender": str(data["Gender"]),

            "Age": float(data["Age"]),

            "Tenure": int(data["Tenure"]),

            "Balance": float(data["Balance"]),

            "NumOfProducts": int(data["NumOfProducts"]),

            "HasCrCard": int(data["HasCrCard"]),

            "IsActiveMember": int(data["IsActiveMember"]),

            "EstimatedSalary": float(data["EstimatedSalary"])

        }


        # Convert customer information into DataFrame
        input_df = pd.DataFrame([customer])


        # =====================================
        # 5. MODEL PREDICTION
        # =====================================

        probability = float(
            model.predict_proba(input_df)[0][1]
        )

        prediction = int(probability >= 0.5)


        # =====================================
        # 6. RISK CLASSIFICATION
        # =====================================

        if probability >= 0.60:

            risk = "High"

        elif probability >= 0.30:

            risk = "Medium"

        else:

            risk = "Low"


        # =====================================
        # 7. RETENTION RECOMMENDATIONS
        # =====================================

        recommendations = get_recommendations(customer)


        # =====================================
        # 8. JSON RESPONSE
        # =====================================

        result = {

            "prediction": int(prediction),

            "churn_probability": float(
                round(probability * 100, 2)
            ),

            "retention_probability": float(
                round((1 - probability) * 100, 2)
            ),

            "risk": str(risk),

            "recommendations": recommendations

        }

        return jsonify(result)


    # =====================================
    # 9. ERROR HANDLING
    # =====================================

    except (ValueError, TypeError, KeyError) as e:

        return jsonify({
            "error": "Invalid customer information: " + str(e)
        }), 400


    except Exception as e:

        return jsonify({
            "error": "Prediction failed: " + str(e)
        }), 500


# =====================================
# 10. RUN FLASK APPLICATION
# =====================================

if __name__ == "__main__":

    app.run(debug=True)
