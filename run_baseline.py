from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from src.train import evaluate, load_model_data, split_data

X, y = load_model_data()
X_train, X_test, y_train, y_test = split_data(X, y)

print("Train rows:", len(y_train), y_train.value_counts().to_dict())
print("Test rows:", len(y_test), y_test.value_counts().to_dict())

always_no = accuracy_score(y_test, [0] * len(y_test))
print("Always-no-refund accuracy:", round(always_no, 4))

model = make_pipeline(StandardScaler(),
                      LogisticRegression(max_iter=1000, random_state=42))
model.fit(X_train, y_train)
res = evaluate(model, X_test, y_test)
for k in ["precision", "recall", "f1", "roc_auc"]:
    print(k, res[k])
print("Confusion matrix [[TN FP] [FN TP]]:")
print(res["confusion"])