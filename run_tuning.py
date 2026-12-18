import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import (GridSearchCV, RandomizedSearchCV,
                                     StratifiedKFold)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier
from src.train import evaluate, load_model_data, split_data

X, y = load_model_data()
X_train, X_test, y_train, y_test = split_data(X, y)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
SCORING = "roc_auc"

grid = GridSearchCV(
    RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1),
    param_grid={"max_depth": [3, 5, 8], "min_samples_leaf": [5, 10, 20]},
    scoring=SCORING, cv=cv)
grid.fit(X_train, y_train)

xgb_space = {
    "max_depth": [2, 3, 4, 5],
    "learning_rate": [0.03, 0.05, 0.1],
    "n_estimators": [100, 200, 300],
    "subsample": [0.7, 0.85, 1.0],
    "min_child_weight": [1, 5, 10],
}
rand = RandomizedSearchCV(
    XGBClassifier(eval_metric="logloss", random_state=42),
    param_distributions=xgb_space, n_iter=12,
    scoring=SCORING, cv=cv, random_state=42)
rand.fit(X_train, y_train)

BAR = chr(124)


def row(cells):
    return BAR + BAR.join(" " + str(c) + " " for c in cells) + BAR


searches = [("random forest", "GridSearchCV", grid),
            ("xgboost", "RandomizedSearchCV", rand)]
lines = [row(["model", "search", "combinations evaluated", "best CV AUC",
              "test precision", "test recall", "test F1", "test ROC AUC"]),
         row(["---"] * 8)]
for name, kind, s in searches:
    res = evaluate(s.best_estimator_, X_test, y_test)
    lines.append(row([name, kind, len(s.cv_results_["params"]),
                      round(s.best_score_, 4), res["precision"],
                      res["recall"], res["f1"], res["roc_auc"]]))

lines.append("")
for name, kind, s in searches:
    lines.append("best_params_ for " + name + ": " + str(s.best_params_))

total = 1
for values in xgb_space.values():
    total *= len(values)
lines.append("XGBoost search space size: " + str(total) + " combinations")

if grid.best_score_ >= rand.best_score_:
    champ_name, champ = "random forest", grid.best_estimator_
else:
    champ_name, champ = "xgboost", rand.best_estimator_
lines.append("Champion by cross-validated AUC: " + champ_name)

baseline = make_pipeline(StandardScaler(),
                         LogisticRegression(max_iter=1000, random_state=42))
baseline.fit(X_train, y_train)
joblib.dump(baseline, "models/model_v1.pkl")
joblib.dump(champ, "models/model_v2.pkl")

text = "\n".join(lines)
print(text)
with open("docs/_task5_draft.md", "w", encoding="utf-8") as f:
    f.write(text)