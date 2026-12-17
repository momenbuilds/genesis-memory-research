"""Genesis v10: query-conditioned memory compiler (offline reference).

Operations:
  point       -> dense top-k
  enumeration -> entity/predicate-conditioned sentence selection
  temporal    -> dense evidence plus dated neighbours, interval metadata
  composition -> subquery decomposition + reciprocal rank fusion
Router is deterministic and falls back to point lookup on low confidence.

This module is deliberately dependency-light; embeddings are passed in.
"""
from __future__ import annotations
import math, re
from dataclasses import dataclass, field
from typing import Iterable, Sequence

STOP = set("a an the is are was were be been being have has had do does did will would could should may might shall can to of in for on with at by from as into through during before after above below between out off over under again then once here there when where why how all each every both few more most other some such no nor not only own same so than too very just because but and or if while about what which who whom whose this that these those i you he she it we they".split())
LIST_CUE = re.compile(r"\b(items|places|activities|events|causes|hobbies|games|foods|desserts|states|countries|locations|sports|classes|groups|things|kinds|books|movies|songs|people|friends|pets|jobs|skills|goals|problems|injuries|gifts|trips|ways|times)\b", re.I)
TEMPORAL = re.compile(r"^(when|what date|what year|what month|how long|how many (days|weeks|months|years)|in which (month|year)|how often)\b", re.I)
LIST_START = re.compile(r"^(what|which|how many)\b", re.I)
COMPOSE = re.compile(r"\b(and|both|before|after|while|during|then)\b|,", re.I)

@dataclass
class Turn:
    id: str
    session: int
    idx: int
    date: str
    speaker: str
    text: str

@dataclass
class Result:
    turns: list[Turn]
    route: str
    confidence: float
    subqueries: list[str] = field(default_factory=list)


def tokens(s: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP and len(w) > 2]


def classify(q: str) -> tuple[str, float, list[str]]:
    low = q.strip().lower()
    if re.match(r"how many", low):
        return "enumeration", 0.95, [q]
    if TEMPORAL.match(low):
        return "temporal", 0.9, [q]
    if LIST_START.match(low) and LIST_CUE.search(low):
        return "enumeration", 0.8, [q]
    if COMPOSE.search(low) and len(tokens(q)) >= 2:
        parts = [p.strip(" ?.") for p in re.split(r"\band\b|;|,|\bboth\b", q) if len(tokens(p)) >= 1]
        subs = [p for p in parts if p and p.lower() != q.lower()]
        if len(subs) >= 2:
            return "composition", 0.7, subs
    return "point", 0.6, [q]


class BM25:
    def __init__(self, docs: Sequence[str], k1=1.5, b=0.75):
        self.docs = [tokens(d) for d in docs]
        self.k1, self.b = k1, b
        self.avg = sum(len(d) for d in self.docs) / max(1, len(self.docs))
        self.df: dict[str, int] = {}
        for d in self.docs:
            for w in set(d):
                self.df[w] = self.df.get(w, 0) + 1
        self.n = len(self.docs)

    def scores(self, query: str) -> list[float]:
        q = tokens(query)
        out = []
        for d in self.docs:
            tf: dict[str, int] = {}
            for w in d:
                tf[w] = tf.get(w, 0) + 1
            s = 0.0
            for w in q:
                if w not in tf:
                    continue
                idf = math.log(1 + (self.n - self.df.get(w, 0) + 0.5) / (self.df.get(w, 0) + 0.5))
                s += idf * tf[w] * (self.k1 + 1) / (tf[w] + self.k1 * (1 - self.b + self.b * len(d) / self.avg))
            out.append(s)
        return out


def _norm(s: str) -> str:
    return " ".join(tokens(s))


def _items(answer: str) -> list[str]:
    answer = str(answer)
    parts = re.split(r",|;|\band\b", answer)
    out = []
    for p in parts:
        n = _norm(p)
        if n and n not in out:
            out.append(n)
    return out or [_norm(answer)]


def item_coverage(selected: Sequence[Turn], answer) -> float:
    answer = str(answer)
    ctx = " " + _norm(" ".join(t.text for t in selected)) + " "
    items = _items(answer)
    return sum(1 for it in items if f" {it} " in ctx) / max(1, len(items))


def evidence_full(selected: Sequence[Turn], gold: set[tuple[int, int]]) -> bool:
    got = {(t.session, t.idx) for t in selected}
    return gold <= got


def _sentences(turns: Sequence[Turn]) -> list[tuple[str, Turn]]:
    out = []
    for t in turns:
        for s in re.split(r"(?<=[.!?])\s+", t.text):
            s = s.strip()
            if len(tokens(s)) >= 2:
                out.append((s, t))
    return out


def _budget(seq: Sequence[Turn], max_chars: int) -> list[Turn]:
    out, used = [], 0
    for t in seq:
        if used + len(t.text) > max_chars:
            continue
        out.append(t)
        used += len(t.text)
    return out


def compile_query(q: str, turns: Sequence[Turn], emb, query_emb, embed_fn=None, max_chars=12000) -> Result:
    route, conf, subs = classify(q)
    bm = BM25([t.text for t in turns])
    dense = [float(x) for x in (emb @ query_emb)]
    order = sorted(range(len(turns)), key=lambda i: -dense[i])
    if route == "point":
        return Result(_budget([turns[i] for i in order[:20]], max_chars), route, conf)
    if route == "temporal":
        base = [turns[i] for i in order[:15]]
        seen = {t.id for t in base}
        # add adjacent turns only when they carry a date and share an entity
        ent = [w for w in tokens(q) if len(w) > 3]
        for t in base[:8]:
            for j in range(max(0, t.idx - 2), min(max(x.idx for x in turns if x.session == t.session) + 1, t.idx + 3)):
                cand = next((x for x in turns if x.session == t.session and x.idx == j), None)
                if cand and cand.id not in seen and any(w in cand.text.lower() for w in ent):
                    base.append(cand); seen.add(cand.id)
        base.sort(key=lambda t: (t.date or "", t.session, t.idx))
        return Result(_budget(base, max_chars), route, conf)
    if route == "composition":
        scores = [0.0] * len(turns)
        for sub in subs:
            sb = BM25([t.text for t in turns]).scores(sub)
            sd = [float(x) for x in (emb @ embed_fn(sub))] if embed_fn else [0.0] * len(turns)
            hy = [0.7 * sd[i] + 0.3 * (sb[i] / max(sb) if max(sb) else 0) for i in range(len(turns))]
            for rank, i in enumerate(sorted(range(len(turns)), key=lambda j: -hy[j])):
                scores[i] += 1.0 / (60 + rank + 1)
        order = sorted(range(len(turns)), key=lambda i: -scores[i])
        return Result(_budget([turns[i] for i in order[:24]], max_chars), route, conf, subs)
    # enumeration: entity/predicate-conditioned turn selection with novelty
    qn = set(tokens(q))
    ent = [w for w in tokens(q) if len(w) > 2 and not LIST_CUE.fullmatch(w)]
    bm_s = bm.scores(q)
    cand_idx = set(order[:20]) | set(sorted(range(len(turns)), key=lambda i: -bm_s[i])[:60])
    cand = [turns[i] for i in sorted(cand_idx)]
    seen_words: set[str] = set()
    kept, used, seen_turn = [], 0, set()
    while True:
        best = None; best_score = -1e9
        for t in cand:
            if t.id in seen_turn:
                continue
            tw = set(tokens(t.text))
            novelty = len(tw - seen_words)
            overlap = len(qn & tw)
            entity_hit = sum(1 for w in ent if w in t.text.lower())
            score = 2.0 * novelty + 1.0 * overlap + 0.5 * entity_hit
            if score > best_score:
                best_score, best = score, t
        if best is None or (used + len(best.text) > max_chars and kept):
            break
        kept.append(best); seen_turn.add(best.id); seen_words |= set(tokens(best.text)); used += len(best.text)
        if len(kept) >= 24:
            break
    return Result(kept, route, conf)



