import joblib
import pandas as pd
from features import extract_features

# Load the trained model
model = joblib.load("saved_models/upi_fraud_model.pkl")

def check_upi(upi_id: str):
    # Extract features from UPI ID
    feats = extract_features(upi_id)

    # Convert to dataframe for model
    df = pd.DataFrame([feats])
    df = df.drop(columns=["bank"])   # bank not used yet
    df = df.astype(int)

    # Predict fraud probability
    prob = model.predict_proba(df)[0][1]  # probability of fraud
    result = model.predict(df)[0]

    return result, prob

if __name__ == "__main__":
    upi = input("Enter UPI ID: ")
    result, prob = check_upi(upi)

    if result == 1:
        print(f"⚠ Fraudulent UPI ID (Probability: {prob:.2f})")
    else:
        print(f"✅ Safe UPI ID (Fraud Probability: {prob:.2f})")