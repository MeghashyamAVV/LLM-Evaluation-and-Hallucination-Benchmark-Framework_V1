"""Small BM25 retriever, no extra dependencies."""
import math
import re
from collections import Counter


def tokens(text: str) -> list:
    return re.findall(r"[a-z0-9]+", text.lower())


class BM25:
    def __init__(self, docs: list, k1: float = 1.5, b: float = 0.75):
        self.docs, self.k1, self.b = docs, k1, b
        self.tf = [Counter(tokens(d)) for d in docs]
        self.avg = sum(sum(t.values()) for t in self.tf) / len(docs)
        df = Counter(w for t in self.tf for w in t)
        self.idf = {w: math.log(1 + (len(docs) - n + 0.5) / (n + 0.5)) for w, n in df.items()}

    def search(self, query: str, k: int = 3) -> list:
        def score(t):
            norm = self.k1 * (1 - self.b + self.b * sum(t.values()) / self.avg)
            return sum(self.idf.get(w, 0) * t[w] * (self.k1 + 1) / (t[w] + norm) for w in set(tokens(query)) if w in t)
        ranked = sorted(range(len(self.docs)), key=lambda i: -score(self.tf[i]))
        return [self.docs[i] for i in ranked[:k]]
