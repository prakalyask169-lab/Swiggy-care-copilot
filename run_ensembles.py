from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier
from src.train import evaluate, load_model_data, split_data

X, y = load_model_data()
X_train, X_test, y_train, y_test = split_data(X, y)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

models = {
    "logistic regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, random_state=42)),
    "random forest": RandomForestClassifier(n_estimators=300, oob_score=True, random_state=42, n_jobs=-1),
    "xgboost": XGBClassifier(n_estimators=200, max_depth=4, learning_rate=0.1,eval_metric="logloss", random_state=42),
}

BAR = chr(124)

def row(cells):
    return BAR + BAR.join(" " + str(c) + " " for c in cells) + BAR


lines = [row(["model", "precision", "recall", "F1", "test ROC AUC","CV mean AUC", "CV std", "train AUC", "train minus CV"]),
         row(["---"] * 9)]

for name, model in models.items():
    model.fit(X_train, y_train)
    res = evaluate(model, X_test, y_test)
    train_auc = roc_auc_score(y_train, model.predict_proba(X_train)[:, 1])
    scores = cross_val_score(model, X_train, y_train, cv=cv, scoring="roc_auc")
    lines.append(row([name, res["precision"], res["recall"], res["f1"],
                      res["roc_auc"], round(scores.mean(), 4),
                      round(scores.std(), 4), round(train_auc, 4),
                      round(train_auc - scores.mean(), 4)]))
    if name == "random forest":
        oob = round(model.oob_score_, 4)

lines.append("")
lines.append("Random forest out-of-bag score (accuracy): " + str(oob))
text = "\n".join(lines)
print(text)
with open("docs/_task4_draft.md", "w", encoding="utf-8") as f:
    f.write(text)