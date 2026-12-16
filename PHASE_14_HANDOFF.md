# Phase 14 handoff

Branch `deepseek-phase13` resumed; Phase 14 work is in `phase14/`. Core
references: `PROJECT_STATE.md`, `phase13/PHASE_13_HANDOFF.md`,
`phase14/PRECOMMIT.md`, `phase14/OFFLINE_RESULTS.md`,
`phase14/DIAGNOSTICS.md`, `phase14/GENESIS_V10_ARCHITECTURE.md`.

## Accounting (verified from the ledger)

| item | USD |
|---|---|
| Phase-14 start ledger | 6.9933 |
| Phase-14 spend (diagnostics) | **0.1859** |
| ledger now | **7.1792** |
| historical adjustment | +0.1298 |
| reconciled | **7.3090** |
| Phase-14 stage cap | 1.5000 (remaining 1.3141) |
| absolute cap / raw guard | 19.6995 / 19.44 |

Coding-agent inference is separate (`phase13/AGENT_COST.md`); OpenCode's
displayed zero cost is not treated as free. No paid request was repeated; all
calls are hash-cached.

## Scientific corrections

- `phase13/COVERAGE_MATH.tex` corrected: evidence **items** vs supporting
  **turns**; 1−1/e only under cardinality, not the character/knapsack budget;
  deployment objectives are estimates, not true completeness; coupon-collector
  result requires uniform iid sampling; independent coverage is an assumption.
- `paper/genesis_phase14_draft.tex` corrected and recompiled.
- v8 discordance recomputed from raw: **1 win / 2 losses / 57 ties**, p=1.0
  (previous "2/1/54" was wrong). v9 remains 2/4/54, p=0.6875.
- Positive-row certificate correction verified complete: theorem requires
  strictly positive `p0` (not merely nonzero) and tests cover the zero-state
  counterexample.
- 43 offline tests pass.

## Evaluation partitions

- All ten LoCoMo conversations are exposed (`phase14/EXPOSURE_LOG.md`); the
  frozen six are preserved but are **not** an untouched confirmation set.
- New exposed development set: `phase14/dev_protocol.json`, 48 questions
  (37 list/count, 8 temporal, 3 single-hop).
- Sealed independent set: `phase14/independent_protocol.json`, 60 LongMemEval-S
  indices with no prior generated-answer evaluation. Not opened.

## Primary hypothesis and result

Query-conditioned compiler implemented (`phase14/v10/memory_compiler.py`) with
point, enumeration, temporal and composition operations, deterministic router
and v7 fallback. Offline gate on 48 dev questions:

| arm | item coverage | context | result |
|---|---|---|---|
| v7 | 0.449 | 1.00x | reference |
| fixed top-60 | 0.519 | 2.9x | context gate fails |
| RRF | 0.423 | 1.0x | worse |
| MMR | 0.448 | 1.0x | no gain |
| v10 | 0.448 | 1.45x | gate fails |

Precommit required +10 points at ≤1.5x. **v10 stopped; v7 retained.** No paid
v10 run, no independent-set opening. Negative result recorded.

## Diagnostics

- Current reader 15/20 vs stronger `claude-haiku-5.5` 16/20 on actual v7
  context; both 14/20 on minimal oracle evidence turns. Reader swap is not the
  main lever at n=20.
- Local BGE-base reader accuracy **35/60** vs remote `text-embedding-3-small`
  **44/60** with the same reader/judge/format; local query latency ~11 ms vs
  ~1,070 ms search. Not adopted; no system-level 100x claim.
- Stage spend 0.1859, well under the 1.50 cap.

## Repository

Public: https://github.com/momenbuilds/genesis-memory-research

Added root `README.md`, `LICENSE` (proprietary/all rights reserved pending
owner choice), `CITATION.cff`, `CONTRIBUTING.md`, `SECURITY.md`,
`THIRD_PARTY_NOTICES.md`, offline CI, SDK/example, `paper/`, `research/`, and
Phase-14 records. Secret scan of current tree and history found no credentials.
LoCoMo is CC BY-NC 4.0, LongMemEval and MemoryBench are MIT; notices added.
Owner authorization is still required before applying any open-source license.

## Remaining

- No required paid work; v10 did not earn a confirmation run.
- Future: fact/event-level index rather than turn-level novelty; more list
  questions in an independent set; local-first remote-fallback with tail
  latency; owner license decision.
