import math
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from src.data import read_tickets
from src.text import preprocess, tfidf_manual

tk = read_tickets("data/raw/tickets.csv")
corpus = [preprocess(t) for t in tk["ticket_text"]]
docs = [" ".join(tokens) for tokens in corpus]

cv = CountVectorizer(token_pattern=r"\S+")
bow = cv.fit_transform(docs)
tv = TfidfVectorizer(token_pattern=r"\S+")
tfidf = tv.fit_transform(docs)

def zero_pct(m):
    return round(100 * (1 - m.nnz / (m.shape[0] * m.shape[1])), 2)

BAR = chr(124)

def row(cells):
    return BAR + BAR.join(" " + str(c) + " " for c in cells) + BAR


lines = ["Vocabulary size: " + str(len(cv.vocabulary_)), "",
         row(["matrix", "shape", "zero cells %"]), row(["---"] * 3),
         row(["Bag of Words", bow.shape, zero_pct(bow)]),
         row(["TF-IDF", tfidf.shape, zero_pct(tfidf)]), ""]

i = next(k for k, d in enumerate(corpus) if "refund" in d)
term = "refund"
n, c = len(corpus[i]), corpus[i].count(term)
N = len(corpus)
df_ = sum(1 for d in corpus if term in d)
tf = c / n
idf = math.log(N / df_)
lines += ["Ticket chosen: row " + str(i) + ": " + tk["ticket_text"][i],
          "Preprocessed tokens: " + " ".join(corpus[i]), "",
          "Term: " + term,
          "tf = count / total terms = " + str(c) + " / " + str(n) + " = "
          + str(round(tf, 6)),
          "idf = ln(total documents / documents containing the term) = ln("
          + str(N) + " / " + str(df_) + ") = " + str(round(idf, 6)),
          "tf-idf = tf x idf = " + str(round(tf * idf, 6)),
          "tfidf_manual output = " + str(round(tfidf_manual(corpus, i, term), 6)),
          "", "Five highest-scoring terms of this ticket (tfidf_manual):"]
scores = {w: tfidf_manual(corpus, i, w) for w in set(corpus[i])}
for w, s in sorted(scores.items(), key=lambda x: -x[1])[:5]:
    lines.append("- " + w + ": " + str(round(s, 6)))

lines += ["", "Class balance (tickets per category):", "", row(["category", "tickets"]), row(["---"] * 2)]
for cat, count in tk["category"].value_counts().items():
    lines.append(row([cat, count]))

out = "\n".join(lines)
print(out)
with open("docs/_c2_draft.md", "w", encoding="utf-8") as f:
    f.write(out)