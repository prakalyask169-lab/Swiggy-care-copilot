import pandas as pd
from sklearn.metrics import (confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split

TARGET = "refund_requested"
DROP_COLUMNS = ["order_id", "customer_id", "order_date", "city", "membership_level"]

def load_model_data(path="data/processed/orders_model.csv"):
    """Return the model inputs X and the target y"""
    df = pd.read_csv(path)
    y = df[TARGET]
    X = df.drop(columns=[TARGET] + DROP_COLUMNS)
    X = pd.get_dummies(X, columns=["segment", "distance_band"], dtype=int)
    for col in X.columns:
        if X[col].dtype == bool:
            X[col] = X[col].astype(int)
    return X, y


def split_data(X, y):
    """80/20 split that keeps the refund rate the same in both parts"""
    return train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)


def evaluate(model, X_test, y_test, threshold=0.5):
    """Precision, recall, F1, ROC AUC and confusion matrix on the test set"""
    proba = model.predict_proba(X_test)[:, 1]
    pred = (proba >= threshold).astype(int)
    return {
        "precision": round(precision_score(y_test, pred), 4),
        "recall": round(recall_score(y_test, pred), 4),
        "f1": round(f1_score(y_test, pred), 4),
        "roc_auc": round(roc_auc_score(y_test, proba), 4),
        "confusion": confusion_matrix(y_test, pred),
    }