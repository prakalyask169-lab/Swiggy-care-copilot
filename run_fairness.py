import joblib
from sklearn.metrics import precision_score, recall_score
from src.predict import RISK_THRESHOLD
from src.train import load_model_data, split_data

X, y = load_model_data()
X_train, X_test, y_train, y_test = split_data(X, y)
model = joblib.load("models/model_v2.pkl")
proba = model.predict_proba(X_test)[:, 1]
pred = (proba >= RISK_THRESHOLD).astype(int)

groups = {"Metro": X_test["city_tier_Metro"] == 1, "Tier-2": X_test["city_tier_Tier-2"] == 1}

BAR = chr(124)

def row(cells):
    return BAR + BAR.join(" " + str(c) + " " for c in cells) + BAR


lines = ["Threshold used: " + str(RISK_THRESHOLD), "", row(["group", "test orders", "actual refunds", "share predicted risky",
              "recall", "precision"]), row(["---"] * 6)]
stats = {}
for name, mask in groups.items():
    m = mask.values
    yt, yp = y_test.values[m], pred[m]
    stats[name] = {"share": yp.mean(), "recall": recall_score(yt, yp, zero_division=0),
                   "precision": precision_score(yt, yp, zero_division=0)}
    lines.append(row([name, int(m.sum()), int(yt.sum()),
                      round(stats[name]["share"], 4),
                      round(stats[name]["recall"], 4),
                      round(stats[name]["precision"], 4)]))

lines += ["", "Absolute gaps (Metro minus Tier-2):"]
for key, label in [("share", "demographic parity (share predicted risky)"),
                   ("recall", "equalized odds, recall"),
                   ("precision", "equalized odds, precision")]:
    gap = abs(stats["Metro"][key] - stats["Tier-2"][key])
    lines.append("- " + label + ": " + str(round(gap, 4)))

text = "\n".join(lines)
print(text)
with open("docs/_task8_draft.md", "w", encoding="utf-8") as f:
    f.write(text)