"""Minimal dependency-free memory SDK (BM25 turn store).

This is an illustrative interface, not the evaluated Genesis v7 system. The
evaluated system uses dense embeddings through a remote API; this SDK is
offline, deterministic and suitable for examples and CI.
"""
from __future__ import annotations
import math, re
from dataclasses import dataclass

_STOP = set("a an the is are was were be to of in for on with at by from as and or not".split())

def _tok(s: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in _STOP and len(w) > 2]

@dataclass
class MemoryItem:
    date: str
    speaker: str
    text: str
    def render(self) -> str:
        return f"[{self.date}] {self.speaker}: {self.text}"

class Memory:
    def __init__(self):
        self.items: list[MemoryItem] = []
        self.docs: list[list[str]] = []
        self.df: dict[str, int] = {}

    def add(self, date: str, speaker: str, text: str) -> None:
        toks = _tok(text)
        self.items.append(MemoryItem(date, speaker, text))
        self.docs.append(toks)
        for w in set(toks):
            self.df[w] = self.df.get(w, 0) + 1

    def search(self, query: str, k: int = 5) -> list[str]:
        q = _tok(query)
        n = len(self.docs)
        if not n:
            return []
        avg = sum(len(d) for d in self.docs) / n
        scored = []
        for i, d in enumerate(self.docs):
            tf = {}
            for w in d:
                tf[w] = tf.get(w, 0) + 1
            s = 0.0
            for w in q:
                if w not in tf:
                    continue
                idf = math.log(1 + (n - self.df.get(w, 0) + 0.5) / (self.df.get(w, 0) + 0.5))
                s += idf * tf[w] * 2.5 / (tf[w] + 1.5 * (1 - 0.75 + 0.75 * len(d) / avg))
            scored.append((s, i))
        scored.sort(reverse=True)
        return [self.items[i].render() for s, i in scored[:k] if s > 0]
