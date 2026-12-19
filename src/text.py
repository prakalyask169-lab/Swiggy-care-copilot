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


def tfidf_manual(corpus, doc_index, term):
    """TF-IDF of one term in one document.
    corpus is a list of token lists. tf = count of the term in the document
    divided by the number of terms in the document. idf = ln(total documents
    divided by documents containing the term)"""
    doc = corpus[doc_index]
    if not doc:
        return 0.0
    tf = doc.count(term) / len(doc)
    containing = sum(1 for d in corpus if term in d)
    if containing == 0:
        return 0.0
    return tf * math.log(len(corpus) / containing)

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

   
