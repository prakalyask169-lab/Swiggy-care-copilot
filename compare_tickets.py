import joblib
import numpy as np
import torch
from sklearn.metrics import classification_report
from src.text import LABELS, TicketMLP, embed_texts, light_clean, split_tickets

X_train, X_test, y_train, y_test = split_tickets()
texts, truth = X_test.values, y_test.values

tfidf = joblib.load("models/ticket_tfidf_v1.pkl")
pred_t = tfidf.predict(X_test)

net = TicketMLP(n_classes=len(LABELS))
net.load_state_dict(torch.load("models/ticket_mlp_v1.pt"))
net.eval()
emb = torch.tensor(embed_texts([light_clean(t) for t in texts]), dtype=torch.float32)
with torch.no_grad():
    pred_m = np.array(LABELS)[net(emb).argmax(dim=1).numpy()]

rep_t = classification_report(truth, pred_t, output_dict=True, zero_division=0)
rep_m = classification_report(truth, pred_m, output_dict=True, zero_division=0)
macro_t, macro_m = rep_t["macro avg"]["f1-score"], rep_m["macro avg"]["f1-score"]
better = "MLP" if macro_m >= macro_t else "TF-IDF"

BAR = chr(124)

def row(cells):
    return BAR + BAR.join(" " + str(c) + " " for c in cells) + BAR


lines = [row(["metric", "TF-IDF + logistic regression", "embeddings + MLP"]),
         row(["---"] * 3),
         row(["macro-F1", round(macro_t, 4), round(macro_m, 4)])]
for lab in LABELS:
    lines.append(row(["F1 " + lab, round(rep_t[lab]["f1-score"], 4),
                      round(rep_m[lab]["f1-score"], 4)]))

wrong_t = [i for i in range(len(truth)) if pred_t[i] != truth[i]]
wrong_m = [i for i in range(len(truth)) if pred_m[i] != truth[i]]
first, second = (wrong_m, wrong_t) if better == "MLP" else (wrong_t, wrong_m)
order = first + [i for i in second if i not in first]

lines += ["", "Better classifier by macro-F1: " + better,
          "Wrong test tickets: TF-IDF " + str(len(wrong_t)) + ", MLP "
          + str(len(wrong_m)) + ", distinct " + str(len(order)), "",
          row(["#", "ticket text", "true category", "TF-IDF predicted",
               "MLP predicted", "wrong in"]), row(["---"] * 6)]
for n, i in enumerate(order, 1):
    w = ("both" if i in wrong_t and i in wrong_m
         else "TF-IDF" if i in wrong_t else "MLP")
    lines.append(row([n, texts[i], truth[i], pred_t[i], pred_m[i], w]))

out = "\n".join(lines)
print(out)
with open("docs/_c6_draft.md", "w", encoding="utf-8") as f:
    f.write(out)