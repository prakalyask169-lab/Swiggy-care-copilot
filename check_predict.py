import pandas as pd
from src.predict import RISK_THRESHOLD, load_model, predict_batch, predict_one

load_model("v1")
load_model("v2")
print("Both models load. RISK_THRESHOLD =", RISK_THRESHOLD)

clean = pd.read_csv("data/processed/orders_clean.csv")
scores = predict_batch("data/processed/orders_clean.csv", "data/processed/risk_scores.csv")
sample = clean.sample(20, random_state=42)
diffs = []
for idx, rec in sample.iterrows():
    one = predict_one(rec.to_dict())
    diffs.append(abs(one - scores.loc[idx, "risk_probability"]))
print("Rows scored:", len(scores))
print("Largest difference over 20 orders:", max(diffs))
print("Flagged as risky:", int(scores["flag"].sum()))
