\# Model registry



| version | file | training data | model type | key hyperparameters | test ROC AUC | test F1 | date |

|---|---|---|---|---|---|---|---|

| v1 | models/model\_v1.pkl | data/processed/orders\_model.csv (80% train split) | Logistic regression in a StandardScaler pipeline (untuned baseline) | C=1.0, max\_iter=1000, random\_state=42 | 0.7908 | 0.3429 | 18-12-2026 |

| v2 | models/model\_v2.pkl | data/processed/orders\_model.csv (80% train split) | XGBoost classifier (tuned with RandomizedSearchCV) | subsample=0.7, n\_estimators=100, min\_child\_weight=1, max\_depth=2, learning\_rate=0.05 | 0.7896 | 0.3462 | 18-12-2026 |



Notes:

\- Test F1 is at the default 0.5 threshold. At RISK\_THRESHOLD = 0.2 the champion (v2) has F1 0.4216 and recall 0.4588.

\- v2 is the champion because its 5-fold cross-validated ROC AUC (0.7759) beat the random forest (0.7631) and the baseline (0.765). Its test ROC AUC is slightly lower than v1's, which is within the noise of an 800-order test set.

