import joblib
from sklearn.metrics import (confusion_matrix, f1_score, precision_score, recall_score)
from src.train import load_model_data, split_data

COST_FP = 15
COST_FN = 120

X, y = load_model_data()
X_train, X_test, y_train, y_test = split_data(X, y)
model = joblib.load("models/model_v2.pkl")
proba = model.predict_proba(X_test)[:, 1]

BAR = chr(124)

def row(cells):
    return BAR + BAR.join(" " + str(c) + " " for c in cells) + BAR

lines = [row(["threshold", "TN", "FP", "FN", "TP", "precision", "recall", "F1", "total cost INR"]), row(["---"] * 9)]
best = None
for t in [0.2, 0.3, 0.4, 0.5]:
    pred = (proba >= t).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
    cost = int(COST_FP * fp + COST_FN * fn)
    lines.append(row([t, tn, fp, fn, tp,
                      round(precision_score(y_test, pred, zero_division=0), 4),
                      round(recall_score(y_test, pred), 4),
                      round(f1_score(y_test, pred), 4), cost]))
    if best is None or cost < best[1]:
        best = (t, cost)

lines.append("")
lines.append("Cheapest threshold: " + str(best[0]) + " with total cost INR " + str(best[1]))
text = "\n".join(lines)
print(text)
with open("docs/_task6_draft.md", "w", encoding="utf-8") as f:
    f.write(text)