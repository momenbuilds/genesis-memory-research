# Genesis v12 pilot and extraction uncertainty

Architecture: lossless raw turns + structured facts + uncertainty-triggered
source recovery (`phase17/semantic_memory.py`).

## Rule-fact pilot (30 list questions)

A rule extractor over LoCoMo turns produced almost no usable facts for the
query entities.  With fact-first context plus raw v7 fallback, v12 scored
**14/30**, identical to v7; the structured layer added no answers.  This is a
negative result for the rule extractor, not for semantic memory in general.

## Controlled omission/recovery test

World eval, 40% of facts removed at random to simulate extraction miss:

| arm | answer coverage |
|---|---|
| structured facts only | 0.364 |
| targeted source recovery | 0.750 |

Recovery scans the raw turns for the entity/predicate and merges source values.
The recovery arm uses **oracle source-to-fact mapping**, so this is a ceiling
and cost-direction test, not a deployable result.  The practical lesson is that
a thin structured answer benefits from source recovery, but real parsing and
polarity checks are mandatory.

## Status

v12 is not promoted.  The next blocker is reliable real extraction: only after
that should the dual-representation engine be compared to v7 at matched
budgets.
