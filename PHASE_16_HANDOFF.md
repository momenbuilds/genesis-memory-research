# Phase 16 handoff

Read `PROJECT_STATE.md`, `PHASE_15_BENCHMARK_ERRATUM.md`,
`phase16/WORLD_BENCHMARK.md`, `phase16/FACT_EXTRACTION.md`,
`phase16/REPRESENTATION_ABLATION.md`, `phase16/CLAIMS_REGISTER.md`.

## Accounting

| item | USD |
|---|---|
| Phase-16 start | 7.4184 |
| Phase-16 spend | **0.1175** |
| ledger now | **7.5359** |
| historical adjustment | +0.1298 |
| reconciled | **7.6657** |
| Phase-16 ceiling / Stage-B cap | 2.0000 / 0.4000 |
| absolute cap / guard | 19.6995 / 19.44 |

Only Stage-B paid work: fact-extraction pilot ($0.0086) and equal-character
ablation ($0.1009).  No cached request repeated.  Agent inference is separate.

## P0 erratum

`PHASE_15_BENCHMARK_ERRATUM.md` documents the speaker-attribution defect in
`make_synthetic.py` (half the facts spoken by Sam, answers attributed to the
queried person), all 40 fact turns single-sentence, all 50 evidence lists
empty, temporal mismatch, first-eight-turn concentration, v7 top-30 vs v11
6,500 chars, and only three discordant outcomes.  The 19/50 vs 18/50 result is
**withdrawn**; v11 is neither validated nor rejected.  Original files and
hashes are preserved.  Manuscript and claims register updated.

## Corrected benchmark

`phase16/world_benchmark.py` generates an explicit fact world then renders text
with correct speakers.  Dev seed 1601, frozen eval seed 1605; zero validation
errors, non-empty evidence, counterfactual attribution/date checks pass.
Executable queries define every answer.

Frozen eval (300-word budget), support coverage:

| mode | turn | sentence | fact index |
|---|---|---|---|
| A one/turn | 0.917 | 0.917 | 1.000 |
| B separate sentences | 0.900 | **0.938** | 1.000 |
| C single sentence | 0.900 | 0.938 | 1.000 |
| D related | 0.900 | 0.900 | 1.000 |
| E unrelated | 0.887 | **0.938** | 1.000 |
| F contradictions | 0.912 | **0.938** | 1.000 |
| G distributed | 0.917 | 0.917 | 1.000 |
| H aliases | 0.917 | 0.917 | 1.000 |

Fact-index context is 5–13% of turn words but is an oracle over correct facts.

## Fact extraction / index

Haiku extractor on 25 templated multi-sentence turns: object recall 1.00,
speaker accuracy 1.00, one duplicate object flagged as hallucination, cost
$0.0086.  Entity-predicate index answers 320/320 oracle queries with provenance.
This validates the pipeline, not messy real conversations.

## v11 ablation

Equal-character 30 list questions: v7 14/30, v11 18/30, v11-equal 18/30,
v7-expanded 15/30; chars 5,395 vs 5,402 and prompt tokens 2,014 vs 1,999; paired 1/5, p=0.219.  Extra context is
not the sole explanation, but the precommitted p≤0.20 threshold is missed and
only six questions are discordant.  v11 remains unconfirmed; v7 default; sealed
LongMemEval-S not opened.

## Deliverables / repo

New `phase16/` generator, executable queries, evidence annotations, validation,
fact extractor, fact index, ablations, erratum, math update, claims, matrix.
Updated manuscript (`paper/genesis_phase16_draft.pdf`), README, research index.
Tests: 49 existing + Phase-16 tests below.  CI rerun after push.

## Next

- Do not open the sealed set for v11.
- Validate extraction on real LoCoMo turns (precision/hallucination) before
  claiming a fact-level architecture.
- Randomize context order and reader/judge runs to estimate variance.
- The next candidate should combine a validated extractor with the
  entity-predicate index, then freeze before independent evaluation.
