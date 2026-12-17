"""Entity-predicate fact index over world-state records (exhaustive query)."""
from __future__ import annotations
from collections import defaultdict
from dataclasses import dataclass

@dataclass(frozen=True)
class FactRecord:
    entity: str
    predicate: str
    value: str
    event_time: str
    valid_from: str
    valid_to: str | None
    speaker: str
    negated: bool
    modality: str
    source_turn: str

class FactIndex:
    def __init__(self, facts, aliases=None):
        self.facts = list(facts)
        self.aliases = {k.lower(): v for k, v in (aliases or {}).items()}
        self.index = defaultdict(list)
        for f in self.facts:
            self.index[(f.entity, f.predicate)].append(f)

    def resolve(self, entity):
        return self.aliases.get(entity.lower(), entity)

    def query(self, entity, predicate, on_date=None, include_history=False):
        out = []
        entity = self.resolve(entity)
        for f in self.index.get((entity, predicate), []):
            if f.negated: continue
            if f.modality != "asserted": continue
            if on_date and not (f.valid_from <= on_date and (f.valid_to is None or f.valid_to >= on_date)):
                continue
            out.append(f)
        return out

    def query_events(self, entity, predicate, start, end):
        entity = self.resolve(entity)
        return [f for f in self.index.get((entity, predicate), [])
                if not f.negated and f.modality == "asserted" and start <= f.event_time <= end]

    def values(self, entity, predicate, on_date=None):
        seen, vals = set(), []
        for f in self.query(entity, predicate, on_date):
            if f.value not in seen:
                seen.add(f.value); vals.append(f.value)
        return vals

    def sources(self, entity, predicate, on_date=None):
        return sorted({f.source_turn for f in self.query(entity, predicate, on_date) if f.source_turn})
