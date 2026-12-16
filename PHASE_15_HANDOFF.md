# Phase 15 handoff

> **Erratum (Phase 16):** the synthetic 19/50 vs 18/50 result discussed below
> is invalid due to a speaker-attribution defect.  See
> `PHASE_15_BENCHMARK_ERRATUM.md`; do not use it as evidence against v11.

Resume files: `PROJECT_STATE.md`, this file,
`phase15/REPRESENTATION_GRANULARITY_RESEARCH.md`,
`phase15/SEMANTIC_INTERFERENCE_MATHEMATICS.tex`,
`phase15/METRIC_AUDIT.md`, `phase15/CLAIMS_REGISTER.md`.

## Accounting

| item | USD |
|---|---|
| Phase-15 start ledger | 7.1792 |
| Phase-15 spend | **0.2392** |
| ledger now | **7.4184** |
| historical adjustment | +0.1298 |
| reconciled | **7.5482** |
| Phase-15 development cap | 2.5000 (remaining 2.2608) |
| absolute cap / raw guard | 19.6995 / 19.44 |

No cached request was repeated. Agent inference remains separate and is not
assumed free.

## Confounds fixed

- Offline gate encoder: remote `text-embedding-3-small` cache filled for all
  dev turns and views (0.0074); local BGE-base compared separately.
- Retrieval depth: production v7 uses top-30, not top-20.  Factorial:

| encoder | k | literal | semantic | evidence recall |
|---|---|---|---|---|
| remote | 20 | 0.417 | 0.496 | 0.685 |
| remote | 30 | 0.433 | 0.532 | 0.710 |
| local BGE-base | 20 | 0.349 | 0.394 | 0.605 |
| local BGE-base | 30 | 0.387 | 0.453 | 0.658 |

Matched local top-30 reader is **39/60** vs remote **44/60**; the Phase-14
35/60 was partly a top-20 artifact, but an encoder gap remains.

## Primary representation result

Sentence/multi-vector indexing (turn scored by max sentence view, full turn
reconstructed) on the exposed dev set:

- list/count 30: v7 **14/30**, multi-vector **20/30**, 1.21× context, paired
  1/7, p=0.0703.
- full 48 with list routing: v7 **28/48**, router **34/48**, 1.13× context,
  paired 1/7, p=0.0703.
- offline item coverage: v7 0.433 → multi-vector 0.507; sentence 0.473;
  clause 0.468; event 0.270; exhaustive scan 0.417.
- retrieval-only CPU latency: v7 0.32 ms, multi-vector 2.45 ms (p95 3.07),
  sentence index multiplier 2.86×; reader latency dominates end-to-end.

## Independent mechanism test

Procedurally generated benchmark frozen before evaluation (seed 20261216, 50
questions, multi-fact turns, 200-turn histories): v7 **19/50**, v11 **18/50**,
literal coverage 0.423→0.473, context 2.47×.  The precommitted +3 gate failed.
**v11 is not promoted; v7 remains the default.**  The sealed LongMemEval-S set
was not opened.

## Metric validation

20-row audit: 18/20 agree with human item-level assessment.  Numeric answers can
false-positive (row 5: `2 weekends` counted as the answer 2) and literal matching
false-negatives on aliases/separated tokens (row 10).  Semantic coverage is
reported separately; official judge remains primary.

## Mathematical work

`COVERAGE_MATH.tex` corrected: positive-weight full coverage; independent-item
and uniform coupon-collector models separated; heuristic not called complete;
temporal correctness is task-defined.  New
`SEMANTIC_INTERFERENCE_MATHEMATICS.tex` proves dilution under an orthonormal
additive model, a collision impossibility result, and a negation counterexample;
real embeddings are not assumed additive.

## Deliverables / repository

New: `phase15/` implementations, results, metric audit, synthetic protocol,
claims, competitive matrix, math PDF, this handoff.  Updated:
`PROJECT_STATE.md`, manuscript (Phase-15 section), repo README/CI/tests.
`genesis_phase15_review.zip` includes all tests (not only the incremental
test file), source, protocols, results and paper; 49 offline tests pass.
External datasets/models are documented in `MODELS.md` with hashes or download
instructions.

No external submission.  Repository remains all rights reserved pending owner
license authorization.

## Next

- Do not tune on the synthetic set or open the sealed set for v11.
- Investigate why extra evidence did not convert into reader correctness
  (context ordering, judge strictness, noisy sentences).
- A fact-level extractor with negation/temporal scope is the next mechanism,
  not more novelty-based selection.
