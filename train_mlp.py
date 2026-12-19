import numpy as np
import torch
from sklearn.metrics import classification_report, confusion_matrix
from torch import nn
from src.text import TicketMLP, embed_texts, light_clean, split_tickets

torch.manual_seed(42)
X_train, X_test, y_train, y_test = split_tickets()
labels = sorted(y_train.unique())
idx = {lab: i for i, lab in enumerate(labels)}

E_train = embed_texts([light_clean(t) for t in X_train])
E_test = embed_texts([light_clean(t) for t in X_test])
assert E_train.shape[1] == 384 and E_test.shape[1] == 384

Xtr = torch.tensor(E_train, dtype=torch.float32)
Xte = torch.tensor(E_test, dtype=torch.float32)
ytr = torch.tensor([idx[c] for c in y_train], dtype=torch.long)
yte = np.array([idx[c] for c in y_test])

model = TicketMLP(n_classes=len(labels))
loss_fn = nn.CrossEntropyLoss()
LR = 0.01
EPOCHS = 200
optimizer = torch.optim.Adam(model.parameters(), lr=LR, weight_decay=1e-4)

history = []
model.train()
for epoch in range(1, EPOCHS + 1):
    optimizer.zero_grad()           # 1. clear gradients
    logits = model(Xtr)             # 2. forward pass
    loss = loss_fn(logits, ytr)     # 3. loss on raw logits and integer classes
    loss.backward()                 # 4. backward pass
    optimizer.step()                # 5. parameter update
    if epoch % 10 == 0:
        history.append((epoch, round(loss.item(), 4)))

model.eval()
with torch.no_grad():
    pred = model(Xte).argmax(dim=1).numpy()
    train_pred = model(Xtr).argmax(dim=1).numpy()
torch.save(model.state_dict(), "models/ticket_mlp_v1.pt")

BAR = chr(124)

def row(cells):
    return BAR + BAR.join(" " + str(c) + " " for c in cells) + BAR

rep = classification_report(yte, pred, target_names=labels, output_dict=True,
                            zero_division=0)
cm = confusion_matrix(yte, pred)
train_acc = (train_pred == ytr.numpy()).mean()
test_acc = (pred == yte).mean()

lines = ["Embeddings: " + str(E_train.shape) + " train, " + str(E_test.shape)
         + " test (384 columns, asserted in code).",
         "Optimiser: Adam, learning rate " + str(LR) + ", " + str(EPOCHS)
         + " epochs, full batch. Regularisation: dropout 0.3 plus weight "
         "decay 1e-4.", "",
         row(["epoch", "training loss"]), row(["---"] * 2)]
for e, l in history:
    lines.append(row([e, l]))
lines += ["", row(["category", "precision", "recall", "F1", "support"]),
          row(["---"] * 5)]
for lab in labels:
    r = rep[lab]
    lines.append(row([lab, round(r["precision"], 4), round(r["recall"], 4), round(r["f1-score"], 4), int(r["support"])]))
lines += ["", "Macro-F1: " + str(round(rep["macro avg"]["f1-score"], 4)),
          "Train accuracy (eval mode): " + str(round(train_acc, 4)),
          "Test accuracy (eval mode): " + str(round(test_acc, 4)), "",
          row(["true vs predicted"] + labels),
          row(["---"] * (len(labels) + 1))]
for lab, vals in zip(labels, cm):
    lines.append(row([lab] + [int(v) for v in vals]))

out = "\n".join(lines)
print(out)
with open("docs/_c5_draft.md", "w", encoding="utf-8") as f:
    f.write(out)
