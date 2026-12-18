from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier
from src.train import load_model_data, split_data

X, y = load_model_data()
X_train, X_test, y_train, y_test = split_data(X, y)
models = {
    "logistic regression": make_pipeline(
        StandardScaler(), LogisticRegression(max_iter=1000, random_state=42)),
    "random forest": RandomForestClassifier(
        n_estimators=300, oob_score=True, random_state=42, n_jobs=-1),
    "xgboost": XGBClassifier(
        n_estimators=200, max_depth=4, learning_rate=0.1,
        eval_metric="logloss", random_state=42),
}
for name, m in models.items():
    m.fit(X_train, y_train)
    tn, fp, fn, tp = confusion_matrix(y_test, m.predict(X_test)).ravel()
    print(name, "TN", tn, "FP", fp, "FN", fn, "TP", tp)