from flask import Flask, request, jsonify
import joblib
import pandas as pd
import sys
import os

# To import features.py from src/
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))
from features import extract_features

# Load trained model
model = joblib.load("saved_models/upi_fraud_model.pkl")

app = Flask(__name__)

@app.route("/")
def home():
    return {"message": "UPI Fraud Detection API is running 🚀"}

@app.route("/check_upi", methods=["POST"])
def check_upi():
    data = request.get_json()

    if "upi_id" not in data:
        return jsonify({"error": "upi_id is required"}), 400

    upi_id = data["upi_id"]

    # Extract features
    feats = extract_features(upi_id)
    df = pd.DataFrame([feats])
    df = df.drop(columns=["bank"])
    df = df.astype(int)

    # Predict
    prob = model.predict_proba(df)[0][1]
    result = int(model.predict(df)[0])

    response = {
        "upi_id": upi_id,
        "fraudulent": bool(result),
        "fraud_probability": round(float(prob), 2),
        "advice": "⚠ सावधान! यह UPI ID संदिग्ध है।" if result else " सुरक्षित दिख रही है। सावधानी से भुगतान करें।"
    }

    return jsonify(response)

if __name__ == "__main__":
    app.run(debug=True, port=5000)