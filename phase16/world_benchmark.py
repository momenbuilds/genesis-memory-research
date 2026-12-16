"""World-state synthetic benchmark with executable ground truth.

Facts are generated first (entity, predicate, value, time, validity, speaker,
negation, modality, source turn).  Conversation text is rendered from those
facts; questions and answers are produced by queries over the same facts.
"""
from __future__ import annotations
import json, random, hashlib, re
from dataclasses import dataclass, asdict, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
PEOPLE = ["Ari", "Bea", "Cyrus", "Dana", "Eli"]
ALIAS = {"Ari": "A", "Bea": "B", "Cyrus": "Cy", "Dana": "Dee", "Eli": "E"}
VALUES = {
    "possessions": ["sneakers", "comics", "coins", "vinyl records", "model cars", "postcards", "jerseys", "cameras"],
    "visits": ["Lisbon", "Osaka", "Denver", "Cairo", "Oslo", "Lima", "Perth", "Kyoto"],
    "hobbies": ["pottery", "kayaking", "chess", "running", "painting", "climbing", "cooking", "birdwatching"],
    "pets": ["Pixel", "Miso", "Kiwi", "Clover"],
    "foods": ["ramen", "tamales", "falafel", "pierogi", "paella", "dumplings"],
    "jobs": ["teacher", "engineer", "nurse", "baker"],
}

@dataclass
class Fact:
    id: str
    entity: str
    predicate: str
    value: str
    event_time: str
    valid_from: str
    valid_to: str | None
    speaker: str
    negated: bool
    modality: str
    source_turn: str = ""
    text: str = ""

@dataclass
class Turn:
    id: str
    session: int
    idx: int
    date: str
    speaker: str
    text: str
    fact_ids: list[str] = field(default_factory=list)

def build_world(seed: int):
    rng = random.Random(seed)
    facts = []
    def add(entity, pred, value, t, vf, vt=None, neg=False, mod="asserted"):
        i = len(facts)
        facts.append(Fact(f"f{i}", entity, pred, value, t, vf, vt, entity, neg, mod))
    for p in PEOPLE:
        vals = {k: rng.sample(v, min(len(v), n)) for k, v in VALUES.items() for n in [4 if k != "hobbies" else 3]}
        # fix selection counts
    facts.clear()
    for p in PEOPLE:
        poss = rng.sample(VALUES["possessions"], 4)
        vis = rng.sample(VALUES["visits"], 4)
        hob = rng.sample(VALUES["hobbies"], 3)
        pet = rng.sample(VALUES["pets"], 2)
        food = rng.sample(VALUES["foods"], 3)
        job = rng.choice(VALUES["jobs"])
        for v in poss: add(p, "possesses", v, "2023-01-10", "2020-01-01")
        for i, v in enumerate(vis): add(p, "visited", v, f"2023-0{i+2}-10", f"2023-0{i+2}-10")
        for v in hob: add(p, "hobby", v, "2023-01-15", "2020-01-01")
        for v in pet: add(p, "pet", v, "2023-02-01", "2020-01-01")
        for v in food: add(p, "likes_food", v, "2023-01-20", "2020-01-01")
        add(p, "job", job, "2022-01-01", "2022-01-01", "2024-12-31")
        # old preference + correction
        old = rng.choice([x for x in VALUES["foods"] if x not in food])
        add(p, "likes_food", old, "2022-01-01", "2022-01-01", "2022-12-31")
        add(p, "likes_food", food[0], "2023-03-01", "2023-03-01")
        # cancelled/hypothetical
        add(p, "visited", rng.choice([x for x in VALUES["visits"] if x not in vis]), "2023-05-01", "2023-05-01", mod="cancelled")
    return facts

def render(facts, mode, rng):
    turns = []; session = 1; idx = 0
    def emit(group, compound=False):
        nonlocal session, idx
        if not group: return
        spk = group[0].speaker
        if compound:
            text = "; ".join(f.text for f in group)
        else:
            text = " ".join(f.text for f in group)
        tid = f"s{session}:t{idx}"
        for f in group:
            f.source_turn = tid
        turns.append(Turn(tid, session, idx, "2023-03-01", spk, text, [f.id for f in group]))
        idx += 1
    # give each fact an explicit sentence with correct speaker
    for f in facts:
        if f.predicate == "possesses": f.text = f"I collect {f.value}."
        elif f.predicate == "visited":
            f.text = f"I visited {f.value} on {f.event_time}." if f.modality == "asserted" else f"I planned to visit {f.value} but cancelled."
        elif f.predicate == "hobby": f.text = f"My hobby is {f.value}."
        elif f.predicate == "pet": f.text = f"I adopted a pet named {f.value}."
        elif f.predicate == "likes_food": f.text = f"I like {f.value}." if f.valid_to is None or f.valid_to >= "2023-03-01" else f"I used to like {f.value}."
        elif f.predicate == "job": f.text = f"I work as a {f.value}."
    if mode == "A_one_per_turn":
        for f in facts: emit([f])
    elif mode == "B_multi_separate_sentences":
        for p in PEOPLE:
            g=[f for f in facts if f.entity==p]
            for i in range(0,len(g),4): emit(g[i:i+4])
    elif mode == "C_multi_single_sentence":
        groups=[]
        for p in PEOPLE:
            g=[f for f in facts if f.entity==p]
            groups += [g[i:i+4] for i in range(0,len(g),4)]
        for g in groups:
            # keep one grammatical compound sentence but exact same speaker
            text = g[0].text
            for f in g[1:]: text += " and " + f.text.rstrip(".")
            tid = f"s{session}:t{idx}"
            for f in g: f.source_turn = tid
            turns.append(Turn(tid, session, idx, "2023-03-01", g[0].speaker, text + ".", [f.id for f in g]))
            idx += 1
    elif mode == "D_related":
        for p in PEOPLE:
            for pred in ("possesses", "visited", "hobby", "pet", "likes_food", "job"):
                g = [f for f in facts if f.entity==p and f.predicate == pred]
                for i in range(0, len(g), 4): emit(g[i:i+4])
    elif mode == "E_unrelated":
        for p in PEOPLE:
            g=[f for f in facts if f.entity==p]
            for i in range(0,len(g),6): emit(g[i:i+6])
    elif mode == "F_contradictions":
        for p in PEOPLE:
            g=[f for f in facts if f.entity==p]
            for i in range(0,len(g),3): emit(g[i:i+3])
    elif mode == "G_distributed":
        for i, f in enumerate(facts):
            emit([f])
            if i % 3 == 0:
                session += 4; idx = 0
    elif mode == "H_aliases":
        for i, f in enumerate(facts):
            emit([f])
            if i % 2 == 0:
                session += 2; idx = 0
    return turns

def queries(facts):
    q = []; now = "2023-03-01"; n = 0
    def add(text, ans, supports, kind):
        nonlocal n
        q.append({"question": text, "answer": ans,
                  "support_fact_ids": [f.id for f in supports],
                  "support_turns": sorted({f.source_turn for f in supports if f.source_turn}),
                  "kind": kind, "evidence": [f.source_turn for f in supports if f.source_turn]})
        n += 1
    for p in PEOPLE:
        poss = [f for f in facts if f.entity == p and f.predicate == "possesses" and not f.negated]
        vis = [f for f in facts if f.entity == p and f.predicate == "visited" and f.modality == "asserted" and not f.negated]
        hob = [f for f in facts if f.entity == p and f.predicate == "hobby" and not f.negated]
        pet = [f for f in facts if f.entity == p and f.predicate == "pet" and not f.negated]
        foods_now = [f for f in facts if f.entity == p and f.predicate == "likes_food" and not f.negated and (f.valid_to is None or f.valid_to >= now)]
        U=lambda xs: list(dict.fromkeys(x.value for x in xs))
        add(f"What items does {p} collect?", ", ".join(U(poss)), poss, "possessions")
        add(f"Which places has {p} visited?", ", ".join(U(vis)), vis, "visits")
        add(f"What hobbies does {p} have?", ", ".join(U(hob)), hob, "hobbies")
        add(f"What pets does {p} have?", ", ".join(U(pet)), pet, "pets")
        add(f"What foods does {p} currently like?", ", ".join(U(foods_now)), foods_now, "current_preference")
        add(f"How many places has {p} visited?", str(len(vis)), vis, "count")
        tv=[f for f in vis if "2023-03-01" <= f.event_time <= "2023-04-30"]
        add(f"Which places did {p} visit between March 1 and April 30, 2023?",
            ", ".join(U(tv)), tv, "temporal")
        add(f"Does {ALIAS[p]} collect {poss[0].value}?", "yes", [poss[0]], "alias")
    return q

def validate(facts, turns, qs):
    errors = []
    by_id = {f.id: f for f in facts}
    for t in turns:
        for fid in t.fact_ids:
            f = by_id[fid]
            if f.speaker != t.speaker:
                errors.append(f"speaker mismatch {fid}: {f.speaker} vs {t.speaker}")
    for q in qs:
        if not q["evidence"]:
            errors.append(f"empty evidence: {q['question']}")
        for fid in q["support_fact_ids"]:
            f = by_id[fid]
            t = next((x for x in turns if x.id == f.source_turn), None)
            if not t:
                errors.append(f"missing source turn {fid}"); continue
            if f.speaker != t.speaker:
                errors.append(f"attribution {q['question']} {fid}")
            if f.value.lower() not in t.text.lower() and f.predicate != "job":
                errors.append(f"value not in source: {fid} {f.value}")
        # answer must be executable from supports only
        vals = [by_id[x].value for x in q["support_fact_ids"]]
        if q["kind"] in ("possessions", "visits", "hobbies", "pets"):
            if sorted(vals) != sorted(str(q["answer"]).split(", ")):
                errors.append(f"answer mismatch: {q['question']}")
    return errors

def counterfactual_checks(facts, qs):
    """Changing speaker/validity/negation must change an answer."""
    checks = []
    by_id = {f.id: f for f in facts}
    for q in qs:
        if q["kind"] != "possessions": continue
        f = by_id[q["support_fact_ids"][0]]
        old_entity = f.entity
        f.entity = "SomeoneElse"
        new_ans = ", ".join(x.value for x in facts if x.entity == old_entity and x.predicate == "possesses")
        f.entity = old_entity
        checks.append({"question": q["question"], "attribution_change_changes_answer": new_ans != q["answer"]})
        f.negated = True
        neg_ans = ", ".join(x.value for x in facts if x.entity == old_entity and x.predicate == "possesses" and not x.negated)
        f.negated = False
        checks.append({"question": q["question"], "negation_change_changes_answer": neg_ans != q["answer"]})
    for q in qs:
        if q["kind"] != "temporal": continue
        if q["support_fact_ids"]:
            f = by_id[q["support_fact_ids"][0]]
            old = f.event_time; f.event_time = "2023-07-01"
            new_ans = ", ".join(x.value for x in facts if x.entity == f.entity and x.predicate == "visited" and "2023-03-01" <= x.event_time <= "2023-04-30")
            f.event_time = old
            checks.append({"question": q["question"], "date_change_changes_answer": new_ans != q["answer"]})
    return checks

def build(seed, modes):
    facts = build_world(seed); out = []
    for mode in modes:
        fs = [Fact(**asdict(f)) for f in facts]
        turns = render(fs, mode, random.Random(seed))
        qs = queries(fs)
        errs = validate(fs, turns, qs); cf = counterfactual_checks(fs, qs)
        out.append({"mode": mode, "turns": [asdict(t) for t in turns], "questions": qs,
                    "validation_errors": errs, "counterfactual": cf})
    return out

if __name__ == "__main__":
    dev = build(1601, ["A_one_per_turn", "B_multi_separate_sentences", "C_multi_single_sentence",
                       "D_related", "E_unrelated", "F_contradictions", "G_distributed", "H_aliases"])
    ev = build(1605, [m["mode"] for m in dev])
    (HERE / "data" / "world_dev.json").write_text(json.dumps(dev, indent=1))
    (HERE / "data" / "world_eval.json").write_text(json.dumps(ev, indent=1))
    err = sum(len(m["validation_errors"]) for m in dev + ev)
    print("dev modes", len(dev), "eval modes", len(ev), "validation errors", err)
    for m in dev + ev:
        if m["validation_errors"]: print(m["mode"], m["validation_errors"][:3])
