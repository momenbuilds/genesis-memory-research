"""Genesis v11: multi-vector sentence memory with full-turn reconstruction.

A turn is indexed by sentence views.  A turn's retrieval score is the maximum
similarity over its views; the original turn is reconstructed when selected, so
provenance and context are preserved.  This is a standard multi-vector
representation; the contribution here is the controlled measurement.
"""
from __future__ import annotations
import re

def sentence_views(turn: dict) -> list[dict]:
    parts = re.split(r"(?<=[.!?])\s+", turn.get("text", ""))
    out = []
    for s in parts:
        s = s.strip()
        if len(s) > 8:
            out.append({"text": f"[{turn['date']}] {turn['speaker']}: {s}",
                        "turn": turn["id"]})
    return out

def is_list_question(q: str) -> bool:
    ql = q.lower()
    return bool(re.match(r"^(what|which|how many)", ql) and
                (re.search(r"how many", ql) or
                 re.search(r"\b(items|places|activities|events|causes|hobbies|games|foods|"
                           r"desserts|states|countries|locations|sports|classes|groups|things|kinds)\b", ql)))

def score_turns(turn_views: dict[str, list[str]], view_vectors, query_vector):
    """turn_views maps turn id -> view ids; view_vectors maps view id -> vector.
    Returns turn id -> max dot product. Vectors implement @ as dot product."""
    out = {}
    for tid, vids in turn_views.items():
        best = None
        for vid in vids:
            s = float(view_vectors[vid] @ query_vector)
            if best is None or s > best: best = s
        out[tid] = best if best is not None else -1e9
    return out

def select_full_turns(turns: list[dict], scores: dict[str, float], budget: int):
    by = {t["id"]: t for t in turns}
    out, used = [], 0
    for tid in sorted(scores, key=lambda x: -scores[x]):
        t = by.get(tid)
        if not t: continue
        if used + len(t["render"]) > budget: continue
        out.append(t); used += len(t["render"])
    return out
