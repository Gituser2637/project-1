import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import joblib
from features import extract_features

# ========== Step 1: Load dataset ==========
df = pd.read_csv("dataset/upi_fraud_dataset.csv")

# ========== Step 2: Convert UPI IDs → Features ==========
feature_rows = []
for _, row in df.iterrows():
    feats = extract_features(row["upi_id"])
    feats["fraud"] = row["fraud"]  # keep label
    feature_rows.append(feats)

features_df = pd.DataFrame(feature_rows)

# Drop 'bank' for now (we’ll handle encoding later if needed)
X = features_df[["len", "is_numeric", "has_keyword"]]
y = features_df["fraud"]

# Convert booleans → integers (0/1)
X = X.astype(int)

# ========== Step 3: Train/Test Split ==========
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# ========== Step 4: Train Model ==========
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# ========== Step 5: Evaluate ==========
accuracy = model.score(X_test, y_test)
print(f"✅ Model trained with accuracy: {accuracy:.2f}")

# ========== Step 6: Save Model ==========
joblib.dump(model, "saved_models/upi_fraud_model.pkl")
print("💾 Model saved at saved_models/upi_fraud_model.pkl")