import random
import pandas as pd

scam_keywords = ["lottery", "prize", "bonus", "govt", "loan", "scheme", "free", "helpdesk", "offer", "reward"]
bank_handles = ["@upi", "@okaxis", "@okicici", "@okhdfc", "@oksbi", "@paytm", "@ybl", "@apl", "@axl"]

def generate_upi_id(is_fraud):
    if is_fraud:
        keyword = random.choice(scam_keywords)
        name = keyword + str(random.randint(1, 9999))
        handle = random.choice(bank_handles)
        return name + handle
    else:
        safe_names = ["ram", "shyam", "anjali", "vivek", "arjun", "shop", "store", "neha", "amit", "raj"]
        name = random.choice(safe_names) + str(random.randint(1, 9999))
        handle = random.choice(bank_handles)
        return name + handle

rows = []
for i in range(500):
    is_fraud = random.choice([0, 1])
    upi_id = generate_upi_id(is_fraud)
    username, bank = upi_id.split("@")
    rows.append({
        "upi_id": upi_id,
        "len": len(username),
        "is_numeric": username.isdigit(),
        "has_keyword": any(word in username.lower() for word in scam_keywords),
        "bank": "@" + bank,
        "fraud": is_fraud
    })

df = pd.DataFrame(rows)
df.to_csv("dataset/upi_fraud_dataset.csv", index=False)
print("✅ Dataset saved at dataset/upi_fraud_dataset.csv")