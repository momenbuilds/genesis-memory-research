"""Retrieval baselines: BM25, dense (embeddings), hybrid, fixed top-k, temporal.

All operate on a list of document strings and return ranked indices. Pure
Python BM25 (no external deps); dense uses the Go embedding endpoint. These are
the standard baselines Genesis is compared against (item 4).
"""
import math
import re
from collections import Counter
from src.llm.client import embed

_TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(text):
    return _TOKEN.findall(text.lower())


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.docs = [tokenize(d) for d in docs]
        self.k1 = k1
        self.b = b
        self.n = len(docs)
        self.avgdl = sum(len(d) for d in self.docs) / max(1, self.n)
        self.df = Counter()
        for d in self.docs:
            for t in set(d):
                self.df[t] += 1

    def idf(self, t):
        return math.log(1 + (self.n - self.df[t] + 0.5) / (self.df[t] + 0.5))

    def score(self, query):
        q = tokenize(query)
        qf = Counter(q)
        out = []
        for d in self.docs:
            tf = Counter(d)
            dl = len(d)
            s = 0.0
            for t in set(q):
                if t not in tf:
                    continue
                idf = self.idf(t)
                num = tf[t] * (self.k1 + 1)
                den = tf[t] + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
                s += idf * num / den * qf[t]
            out.append(s)
        return out


class Dense:
    def __init__(self, docs, model="qwen3-embedding-8b"):
        self.docs = docs
        self.model = model
        self.vecs, _ = embed(docs, model)

    def score(self, query):
        qv, _ = embed([query], self.model)
        q = qv[0]

        def dot(a, b):
            return sum(x * y for x, y in zip(a, b))

        def norm(a):
            return sum(x * x for x in a) ** 0.5

        qn = norm(q)
        return [dot(q, v) / (qn * (norm(v) or 1)) for v in self.vecs]


def rank(scores):
    return sorted(range(len(scores)), key=lambda i: -scores[i])


def normalize(scores):
    lo, hi = min(scores), max(scores)
    if hi == lo:
        return [0.0] * len(scores)
    return [(s - lo) / (hi - lo) for s in scores]


def hybrid(bm25_scores, dense_scores, alpha=0.5):
    """Combined scores alpha*BM25 + (1-alpha)*dense (both min-max normalized)."""
    return [alpha * a + (1 - alpha) * b
            for a, b in zip(normalize(bm25_scores), normalize(dense_scores))]


def topk(scores, k):
    return rank(scores)[:k]


def temporal(docs, k):
    """Newest-first (docs assumed oldest->newest)."""
    return list(range(len(docs) - 1, max(-1, len(docs) - 1 - k), -1))
