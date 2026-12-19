import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.pipeline import make_pipeline
from src.text import preprocess, split_tickets

X_train, X_test, y_train, y_test = split_tickets()

pipe = make_pipeline(TfidfVectorizer(analyzer=preprocess), LogisticRegression(max_iter=1000, random_state=42))
pipe.fit(X_train, y_train)
pred = pipe.predict(X_test)
joblib.dump(pipe, "models/ticket_tfidf_v1.pkl")

labels = sorted(y_test.unique())
rep = classification_report(y_test, pred, output_dict=True, zero_division=0)
cm = confusion_matrix(y_test, pred, labels=labels)

BAR = chr(124)

def row(cells):
    return BAR + BAR.join(" " + str(c) + " " for c in cells) + BAR

macro = rep["macro avg"]["f1-score"]
lines = ["Split: " + str(len(X_train)) + " training and " + str(len(X_test))
         + " test tickets (80/20, random_state=42, stratified on category). "
         "The TF-IDF vectoriser is fitted on the training tickets only.", "",
         row(["category", "precision", "recall", "F1", "support"]),
         row(["---"] * 5)]
for lab in labels:
    r = rep[lab]
    lines.append(row([lab, round(r["precision"], 4), round(r["recall"], 4), round(r["f1-score"], 4), int(r["support"])]))
lines += ["", "Macro-F1: " + str(round(macro, 4)), "",
          "Confusion matrix (rows = true category, columns = predicted):", "",
          row(["true vs predicted"] + labels), row(["---"] * (len(labels) + 1))]
for lab, vals in zip(labels, cm):
    lines.append(row([lab] + [int(v) for v in vals]))
lines += ["", "Row sums: " + ", ".join(str(int(v.sum())) for v in cm)]

out = "\n".join(lines)
print(out)
print("Macro-F1 at least 0.85:", macro >= 0.85)
with open("docs/_c4_draft.md", "w", encoding="utf-8") as f:
    f.write(out)
