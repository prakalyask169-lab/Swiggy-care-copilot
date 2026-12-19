import torch 
import math
import re
from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from torch import nn

URL = re.compile(r"https?://\S+|www\.\S+")
MENTION = re.compile(r"@\w+")
HASHTAG = re.compile(r"#\w+")          # also removes order references like #ORD000123
ORDER_REF = re.compile(r"\bord\d+\b")  # order references written without a hash
NOT_LETTER = re.compile(r"[^a-z\s]")   # punctuation and digits

_stemmer = PorterStemmer()


def clean_text(s):
    """Lowercase, remove web addresses, mentions, hashtags, order references,
    punctuation and digits, and return the list of word tokens"""
    if not isinstance(s, str):
        return []
    s = s.lower()
    s = URL.sub(" ", s)
    s = MENTION.sub(" ", s)
    s = HASHTAG.sub(" ", s)
    s = ORDER_REF.sub(" ", s)
    s = NOT_LETTER.sub(" ", s)
    return s.split()


def preprocess(s):
    """clean_text, then remove stop words and stem every token"""
    return [_stemmer.stem(w) for w in clean_text(s)
            if w not in ENGLISH_STOP_WORDS]


def preprocess_text(s):
    """The same as preprocess, joined into one string (for vectorisers)"""
    return " ".join(preprocess(s))


def _tokens(d):
    return d.split() if isinstance(d, str) else d


def tfidf_manual(corpus, doc_index, term):
    """TF-IDF of one term in one document (corpus: token lists or strings).
    tf = count of the term / number of terms in the document.
    idf = ln(total documents / documents containing the term)."""
    docs = [_tokens(d) for d in corpus]
    doc = docs[doc_index]
    if not doc:
        return 0.0
    tf = doc.count(term) / len(doc)
    containing = sum(1 for d in docs if term in d)
    if containing == 0:
        return 0.0
    return tf * math.log(len(docs) / containing)


def split_tickets(path="data/raw/tickets.csv"):
    """80/20 split of the tickets, stratified on category (random_state=42)"""
    from sklearn.model_selection import train_test_split
    from src.data import read_tickets
    tk = read_tickets(path)
    return train_test_split(tk["ticket_text"], tk["category"], test_size=0.2, random_state=42, stratify=tk["category"])

_embedder = {}

def get_embedder():
    """Load the sentence-embedding model once and reuse it"""
    if "model" not in _embedder:
        from sentence_transformers import SentenceTransformer
        _embedder["model"] = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedder["model"]

def light_clean(s):
    """Lightly cleaned text for embeddings: cleaned but not stemmed"""
    return " ".join(clean_text(s))

def embed_texts(texts):
    """Embed a list of strings. Returns an array with 384 columns"""
    emb = get_embedder().encode(list(texts), show_progress_bar=False)
    assert emb.shape[1] == 384
    return emb

class TicketMLP(nn.Module):
    """Two Linear layers with a ReLU between them, and dropout for regularisation"""

    def __init__(self, n_in=384, n_hidden=64, n_classes=6, p=0.3):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(n_in, n_hidden), nn.ReLU(), nn.Dropout(p),
            nn.Linear(n_hidden, n_classes))

    def forward(self, x):
        return self.net(x)

LABELS = ["app_or_account", "food_quality", "late_delivery",
          "payment_failure", "refund_status", "wrong_or_missing_item"]
ROUTING_MODEL = "mlp"   # change to "tfidf" if the comparison says TF-IDF is better
_clf = {}


def classify_ticket(text):
    """Return (category, confidence) for one ticket using the chosen classifier"""
    if ROUTING_MODEL == "tfidf":
        if "tfidf" not in _clf:
            import joblib
            _clf["tfidf"] = joblib.load("models/ticket_tfidf_v1.pkl")
        proba = _clf["tfidf"].predict_proba([text])[0]
        k = int(proba.argmax())
        return list(clf["tfidf"].classes)[k], float(proba[k])
    if "mlp" not in _clf:
        net = TicketMLP(n_classes=len(LABELS))
        net.load_state_dict(torch.load("models/ticket_mlp_v1.pt"))
        net.eval()
        _clf["mlp"] = net
    emb = torch.tensor(embed_texts([light_clean(text)]), dtype=torch.float32)
    with torch.no_grad():
        proba = torch.softmax(_clf["mlp"](emb), dim=1)[0]
    k = int(proba.argmax())
    return LABELS[k], float(proba[k]) 
