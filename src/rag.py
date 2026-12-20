import json
import numpy as np
import re
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

SECTION = re.compile(r"^## (P\d{2}) - (.+)$", re.MULTILINE)


def read_policies(path="data/raw/policies.md"):
    """Return the whole policy handbook as one string"""
    with open(path, encoding="utf-8") as f:
        return f.read()


def section_chunks(text):
    """One chunk per policy section (P01 to P12), keeping the policy ID"""
    matches = list(SECTION.finditer(text))
    chunks = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        chunks.append({"chunk_id": m.group(1), "policy_id": m.group(1),
                       "text": text[m.start():end].strip(),
                       "start": m.start(), "end": end})
    return chunks


def fixed_chunks(text, size=200):
    """Cut the whole handbook into chunks of 200 characters"""
    chunks = []
    for n, start in enumerate(range(0, len(text), size), 1):
        piece = text[start:start + size]
        chunks.append({"chunk_id": "F%03d" % n, "policy_id": None,
                       "text": piece, "start": start,
                       "end": start + len(piece)})
    return chunks

def embed_chunks(chunks):
    """Embed every chunk with all-MiniLM-L6-v2. Returns an array with 384 columns"""
    from src.text import embed_texts
    emb = embed_texts([c["text"] for c in chunks]).astype(np.float64)
    assert emb.shape == (len(chunks), 384)
    return emb


def cosine_sim(a, b):
    """Cosine similarity of two vectors: dot product divided by the product of the two vector magnitudes"""
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    dot = np.dot(a, b)
    mag_a = np.sqrt(np.dot(a, a))
    mag_b = np.sqrt(np.dot(b, b))
    if mag_a == 0 or mag_b == 0:
        return 0.0
    return float(dot / (mag_a * mag_b))

STORE_PATH = "data/processed/policy_chunks.json"

def build_store(chunks):
    """Embed the chunks and return a store: a list of entries, each holding the chunk ID, the original text and its vector"""
    vectors = embed_chunks(chunks)
    return [{"chunk_id": c["chunk_id"], "policy_id": c["policy_id"],
             "text": c["text"], "start": c["start"], "end": c["end"],
             "vector": v.tolist()} for c, v in zip(chunks, vectors)]


def save_store(store, path=STORE_PATH):
    """Write the store to a plain JSON text file"""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(store, f, indent=1)


def load_store(path=STORE_PATH):
    """Read a store back from its JSON file"""
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def retrieve(query, k=3, store=None):
    """Embed the query with the same model, score every chunk by cosine
    similarity, and return the top k (chunk ID, text, score), best first"""
    from src.text import embed_texts
    if store is None:
        store = load_store()
    q = embed_texts([query])[0].astype(np.float64)
    scored = [(cosine_sim(q, e["vector"]), e) for e in store]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [{"chunk_id": e["chunk_id"], "policy_id": e["policy_id"],
             "text": e["text"], "start": e["start"], "end": e["end"],
             "score": float(s)} for s, e in scored[:k]]


WORD = re.compile(r"[a-z]+")

def query_words(text):
    """Lowercase words of a text, with stop words removed"""
    return [w for w in WORD.findall(text.lower())
            if w not in ENGLISH_STOP_WORDS]

def keyword_retrieve(query, chunks, k=3):
    """Keyword baseline: a chunk's score is the number of distinct query words
    it contains. Chunks sharing no word with the query are not returned."""
    q = set(query_words(query))
    scored = [(len(q & set(WORD.findall(c["text"].lower()))), c)
              for c in chunks]
    scored.sort(key=lambda p: p[0], reverse=True)
    return [{"chunk_id": c["chunk_id"], "score": s}
            for s, c in scored[:k] if s > 0]


def overlapping_policies(chunk, sections):
    """Policy IDs whose section text overlaps this chunk's text"""
    return [s["policy_id"] for s in sections
            if chunk["start"] < s["end"] and chunk["end"] > s["start"]]


