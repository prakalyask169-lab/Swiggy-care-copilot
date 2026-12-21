import re
import numpy as np
from src.rag import cosine_sim
from src.text import embed_texts

MAX_CONTEXT_TOKENS = 150

NAME = re.compile(r"\b(?i:i am|my name is)\s+([A-Z][a-z]+)")
CITY = re.compile(r"\b(?i:from)\s+([A-Z][a-z]+)")
ORDER = re.compile(r"\bORD\d{6}\b")


def count_tokens(text):
    """Approximate tokens as whitespace-separated words"""
    return len(text.split())


class Memory:
    """One session's memory: conversation buffer, key facts, vector memory"""

    def __init__(self):
        self.buffer = []    # dictionaries with the keys role (user or AI) and text
        self.facts = {}     # name, city, last_order_id
        self.vectors = []   # one entry per user turn: turn number, text, vector
        self.turn = 0

    def add_user(self, text):
        """Record a user turn in the buffer, the key facts and vector memory"""
        self.turn += 1
        self.buffer.append({"role": "user", "text": text})
        self._update_facts(text)
        vec = embed_texts([text])[0].astype(np.float64)
        self.vectors.append({"turn": self.turn, "text": text, "vector": vec})

    def add_ai(self, text):
        """Record an AI answer in the conversation buffer"""
        self.buffer.append({"role": "AI", "text": text})

    def _update_facts(self, text):
        found = NAME.search(text)
        if found:
            self.facts["name"] = found.group(1)
        found = CITY.search(text)
        if found:
            self.facts["city"] = found.group(1)
        ids = ORDER.findall(text)
        if ids:
            self.facts["last_order_id"] = ids[-1]

    def key_facts_text(self):
        return ("Key facts: name " + self.facts.get("name", "unknown")
                + ", city " + self.facts.get("city", "unknown")
                + ", last order " + self.facts.get("last_order_id", "none"))

    def recall(self, query, k=2):
        """The k most similar past user turns, by cosine similarity"""
        if not self.vectors:
            return []
        q = embed_texts([query])[0].astype(np.float64)
        scored = [(cosine_sim(q, v["vector"]), v) for v in self.vectors]
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [{"turn": v["turn"], "text": v["text"], "score": float(s)}
                for s, v in scored[:k]]

    def history_for_prompt(self):
        """The most recent buffer turns that fit in MAX_CONTEXT_TOKENS.
        Older turns are left out of this view but never deleted"""
        view, used = [], 0
        for item in reversed(self.buffer):
            n = count_tokens(item["text"])
            if used + n > MAX_CONTEXT_TOKENS:
                break
            view.append(item)
            used += n
        view.reverse()
        return view