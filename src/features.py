import re

# Load scam keywords from file
with open("assets/scam_keywords.txt", "r", encoding="utf-8") as f:
    SCAM_KEYWORDS = [line.strip().lower() for line in f.readlines() if line.strip()]

def extract_features(upi_id: str) -> dict:
    """
    Extracts numeric features from a UPI ID for fraud detection.
    Returns a dictionary of features.
    """

    try:
        username, bank = upi_id.split("@")
    except ValueError:
        # Invalid UPI ID format
        username = upi_id
        bank = "unknown"

    features = {
        "len": len(username),
        "is_numeric": username.isdigit(),
        "has_keyword": any(word in username.lower() for word in SCAM_KEYWORDS),
        "bank": "@" + bank.lower()
    }

    return features


if __name__ == "__main__":
    # Quick test
    test_upi = "lottery123@upi"
    print("Testing feature extraction on:", test_upi)
    print(extract_features(test_upi))