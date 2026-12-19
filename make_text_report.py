from collections import Counter
from nltk.stem import PorterStemmer, WordNetLemmatizer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from src.data import read_tickets
from src.text import clean_text, preprocess

tk = read_tickets("data/raw/tickets.csv")

bad = 0
for t in tk["ticket_text"]:
    bad += sum(1 for w in clean_text(t) if not (w.isalpha() and w.islower()))
print("Tickets:", len(tk), "| tokens that are not lowercase letters only:", bad)

BAR = chr(124)


def row(cells):
    return BAR + BAR.join(" " + str(c) + " " for c in cells) + BAR


text = tk["ticket_text"]
masks = [text.str.contains("https?://"), text.str.contains("@support"),
         text.str.contains("#ORD"), text.str.isupper(),
         text.str.contains("!!!")]
lines = ["Tokens that are not lowercase letters only (all 900 tickets): " + str(bad), "",
         row(["original ticket", "clean_text", "preprocess (stemmed)"]),
         row(["---"] * 3)]
for mask in masks:
    t = text[mask].iloc[0]
    lines.append(row([t, " ".join(clean_text(t)), " ".join(preprocess(t))]))

stemmer, lemmatizer = PorterStemmer(), WordNetLemmatizer()
counts = Counter(w for t in text for w in clean_text(t)
                 if w not in ENGLISH_STOP_WORDS)
diff = [(w, c) for w, c in counts.most_common()
        if stemmer.stem(w) != lemmatizer.lemmatize(w)]
lines += ["", "Words where stemming and lemmatization differ (most frequent):",
          "", row(["word", "count", "stem (chosen)", "lemma"]),
          row(["---"] * 4)]
for w, c in diff[:10]:
    lines.append(row([w, c, stemmer.stem(w), lemmatizer.lemmatize(w)]))

out = "\n".join(lines)
print(out)
with open("docs/_c1_draft.md", "w", encoding="utf-8") as f:
    f.write(out)