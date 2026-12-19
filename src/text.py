import re
from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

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