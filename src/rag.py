import numpy as np
import re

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

