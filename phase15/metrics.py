"""Evidence metrics for Phase 15.

Separates four things that Phase 14 conflated:
  literal coverage   -- normalized gold items found verbatim
  semantic coverage  -- content-token support (paraphrase/alias tolerant)
  evidence recall    -- annotated source turns retrieved
  reader correctness -- official judge score (not computed here)
"""
from __future__ import annotations
import re

ALIAS = {"mom":"mother","mum":"mother","dad":"father","auntie":"aunt","pixie":"pixie","csgo":"counter strike","ufc":"ultimate fighting championship"}
NUM = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}

def norm(s: str) -> str:
    s = str(s).lower().replace("’", "'")
    s = re.sub(r"[^a-z0-9' ]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

def num_norm(s: str) -> str:
    out = []
    for w in norm(s).split():
        if w in NUM: out.append(str(NUM[w]))
        elif re.fullmatch(r"\d+(st|nd|rd|th)?", w): out.append(re.sub(r"\D", "", w))
        else: out.append(w)
    return " ".join(out)

def items(answer) -> list[str]:
    a = str(answer).strip()
    # split list punctuation first; then "and" only when it separates short items
    parts = re.split(r";|\u2022|\n", a)
    out = []
    for p in parts:
        bits = [b.strip(" .") for b in re.split(r",", p) if b.strip(" .")]
        for b in (bits or [p.strip(" .")]):
            if " and " in b and len(b.split()) <= 8:
                sub = [x.strip(" .") for x in b.split(" and ") if x.strip(" .")]
                out.extend(sub)
            else:
                out.append(b)
    seen = []
    for x in out:
        n = norm(x)
        if n and n not in seen: seen.append(n)
    return seen or [norm(a)]

def _tokens(s): return [ALIAS.get(w, w) for w in num_norm(s).split() if len(w) > 1]

def supports(item: str, context: str, threshold=0.8) -> tuple[bool, bool]:
    it, ctx = num_norm(item), num_norm(context)
    literal = bool(it) and f" {it} " in f" {ctx} "
    if literal: return True, True
    toks = _tokens(item)
    if not toks: return False, False
    ct = set(_tokens(context))
    hit = sum(1 for t in toks if t in ct)
    semantic = hit / len(toks) >= threshold and (len(toks) == 1 or hit >= 2)
    return False, semantic

def coverage(answer, context: str) -> dict:
    its = items(answer)
    rows = []
    for it in its:
        lit, sem = supports(it, context)
        rows.append({"item": it, "literal": lit, "semantic": sem})
    return {"n_items": len(its),
            "literal": sum(r["literal"] for r in rows) / max(1, len(rows)),
            "semantic": sum(r["semantic"] for r in rows) / max(1, len(rows)),
            "items": rows}

def evidence_recall(selected_turn_ids, gold: set[tuple[int, int]]) -> float:
    if not gold: return 0.0
    got = {(int(x.split(":")[1]), int(x.split(":")[2])) for x in selected_turn_ids}
    return len(gold & got) / len(gold)

def evidence_precision(selected_turn_ids, gold: set[tuple[int, int]]) -> float:
    if not selected_turn_ids: return 0.0
    got = {(int(x.split(":")[1]), int(x.split(":")[2])) for x in selected_turn_ids}
    return len(gold & got) / len(got)
