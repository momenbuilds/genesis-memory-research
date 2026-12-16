"""Rule-based source-grounded fact extractor (baseline for v12)."""
import re
from dataclasses import dataclass

@dataclass(frozen=True)
class Fact:
    entity: str
    predicate: str
    value: str
    time: str
    source: str
    speaker: str

PATTERNS = [
    ("possesses", re.compile(r"\b(?:i|we) (?:collect|own)\s+(.+?)(?:[.;]|$)", re.I)),
    ("visited", re.compile(r"\b(?:i|we) (?:visited|went to|have been to)\s+([A-Z][\w' -]+)", re.I)),
    ("hobby", re.compile(r"\b(?:my hobby is|i enjoy|i like to)\s+(.+?)(?:[.;]|$)", re.I)),
    ("pet", re.compile(r"\badopted\s+(?:a|an)\s+\w+\s+named\s+([A-Z][\w-]+)", re.I)),
    ("likes_food", re.compile(r"\bi (?:like|love|enjoy eating)\s+(.+?)(?:[.;]|$)", re.I)),
    ("job", re.compile(r"\bi work as (?:a|an)\s+([\w -]+)", re.I)),
]
def extract(turn):
    out=[]
    for pred,rx in PATTERNS:
        for m in rx.finditer(turn["text"]):
            val=m.group(1).strip(" ,")
            if len(val)<2 or len(val)>80: continue
            out.append(Fact(turn["speaker"],pred,val,turn["date"],turn["id"],turn["speaker"]))
    return out
