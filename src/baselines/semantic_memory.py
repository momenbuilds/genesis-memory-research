"""Dual-representation semantic memory: raw source + structured facts."""
from __future__ import annotations
from dataclasses import dataclass

@dataclass
class Evidence:
    values: list[str]
    sources: list[str]
    confidence: float
    recovered: bool = False

class SemanticMemory:
    def __init__(self, facts, raw_turns):
        self.facts = list(facts)          # objects with entity/predicate/value/source
        self.raw = list(raw_turns)        # objects with id/text/speaker/date

    def structured(self, entity, predicate):
        rows = [f for f in self.facts if f.entity == entity and f.predicate == predicate]
        vals = list(dict.fromkeys(f.value for f in rows))
        src = sorted({f.source for f in rows})
        return Evidence(vals, src, 1.0 if rows else 0.0)

    def uncertainty(self, entity, predicate, query_terms):
        ev = self.structured(entity, predicate)
        # source coverage signal: do raw turns for this entity mention the predicate?
        raw_hits = [t for t in self.raw if getattr(t, "speaker", "") == entity]
        term_hit = sum(1 for t in raw_hits if any(w.lower() in t.text.lower() for w in query_terms))
        coverage = term_hit / max(1, len(raw_hits))
        return {"fact_count": len(ev.values), "source_coverage": coverage,
                "needs_recovery": len(ev.values) == 0 or coverage > 0.05 and len(ev.values) < 2}

    def acquire(self, entity, predicate, query_terms, raw_retriever, budget_chars=6500):
        ev = self.structured(entity, predicate)
        if not self.uncertainty(entity, predicate, query_terms)["needs_recovery"]:
            return ev
        raw = raw_retriever(entity, predicate, query_terms, budget_chars)
        # provenance-first recovery: append raw source turns, keep fact sources first
        ev.recovered = True
        return ev, raw
