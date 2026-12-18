import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from src.train import load_model_data, split_data

X, y = load_model_data()
X_train, X_test, y_train, y_test = split_data(X, y)

BAR = chr(124)

def row(cells):
    return BAR + BAR.join(" " + str(c) + " " for c in cells) + BAR

lines = ["### L2 versus L1 logistic regression (solver: saga, C = 0.1)", ""]
lines.append(row(["penalty", "coefficients", "exactly zero", "test ROC AUC"]))
lines.append(row(["---"] * 4))
removed = []
for penalty, ratio in [("l2", 0), ("l1", 1)]:
    model = make_pipeline(StandardScaler(), LogisticRegression(l1_ratio=ratio, C=0.1, solver="saga", max_iter=5000, random_state=42))
    model.fit(X_train, y_train)
    coef = model.steps[-1][1].coef_[0]
    auc = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1])
    lines.append(row([penalty.upper(), len(coef), int((coef == 0).sum()), round(auc, 4)]))
    if penalty == "l1":
        removed = list(X.columns[coef == 0])
lines.append("")
lines.append("Features removed by L1: " + ", ".join(removed))

rf = RandomForestClassifier(n_estimators=300, max_depth=8, min_samples_leaf=20, oob_score=True, random_state=42, n_jobs=-1)
rf.fit(X_train, y_train)
lines += ["", "### Random forest (tuned settings)", "", "Out-of-bag score: " + str(round(rf.oob_score_, 4)), ""]

impurity = pd.Series(rf.feature_importances_, index=X.columns)
top10 = impurity.sort_values(ascending=False).head(10)
perm = permutation_importance(rf, X_test, y_test, scoring="roc_auc", n_repeats=10, random_state=42, n_jobs=-1)
perm = pd.Series(perm.importances_mean, index=X.columns)

lines.append(row(["feature", "impurity importance", "permutation importance (AUC drop)"]))
lines.append(row(["---"] * 3))
for name, value in top10.items():
    lines.append(row([name, round(value, 4), round(perm[name], 4)]))

text = "\n".join(lines)
print(text)
with open("docs/_task7_draft.md", "w", encoding="utf-8") as f:
    f.write(text)