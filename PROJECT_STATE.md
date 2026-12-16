# PROJECT_STATE — Genesis (updated 2026-12-16, Cairo)

Compact resume file. Read this first, then `PHASE_11_HANDOFF.md` and
`PHASE_11_ERRATA.md`. Historical detail is in `PHASE_2..10_HANDOFF.md`.

## Current milestone

**Phase 11 (correctness, speed, generalisation, reproducibility) complete.**
Branch `deepseek-phase11` from the Phase-10 tip.

- Mathematical corrections: Fano/chain bound, zero-state certificate,
  matrix recurrence, coding assumption, sufficient-statistic/minimality
  language, exact-extrema scope and novelty claims.  See
  `PHASE_11_ERRATA.md`; corrected proofs in `VERIFIED_PROOFS.tex` and
  `MEMORY_FORMATION_MATHEMATICS.tex`.
- Regression tests: 31 pass, including the zero-state counterexample,
  the correct recurrence, exact rectangular extrema, identity extrema and the
  information/coding counterexamples.
- Latency: index-only top-30 over 419 turns is 0.11 ms (small) / 0.51 ms
  (large); persistent matrices 2.46/4.91 MiB; 3–4 s v7 search is the remote
  embedding call, not the index.  MemoryBench provider now has a persistent
  embedding cache (batch 16).
- Independent split: precommitted conv-42 q0-19, Genesis v7 **14/20 (0.70)**,
  Wilson [0.48, 0.86].  Not significant vs dev/reserved 18/20 (Fisher p=0.235;
  pooled p=0.070); one conversation, no matched baseline.  Report 0.90 on
  conv-26/30 and 0.70 on conv-42, not uniform generalisation.
- Phase-10 analysis is now self-contained (`phase10/analyze_matched.py` reads
  archived summaries; verified with `GENESIS_MB_RUNS=/nonexistent`).

## Current strongest architecture

**Genesis v7 = dense-only turn retrieval + compact `[date] speaker: text`
rendering + unchanged reader.**  Retired: BM25 in the turn ranker, certificate
gating, adaptive expansion, v6 selection/neighbours, ledger/two-pass layers,
executable memory, interaction bonuses.  See `FINAL_ARCHITECTURE.md`.

## Latest measured results (MemoryBench LoCoMo, matched harness)

| set | Genesis v7 | Supermemory local | ctx tokens G/S |
|---|---|---|---|
| dev 20 (conv-26 q0-19) | 18/20 (0.90) | 16/20 (0.80) | 1,614 / 2,446 |
| reserved 20 (conv-30 q20-39) | 18/20 (0.90) | 18/20 (0.90) | 1,728 / 3,089 |
| pooled | 36/40 | 34/40 | — |
| independent conv-42 20 | 14/20 (0.70) | not run (no DB) | 1,504 |

Phase-10 paired: pooled 3–1, exact sign p=0.625 — no detectable difference.
Independent-split Fisher vs 18/20: p=0.235 (n.s.).  Do not claim superiority or
uniform conversation-level generalisation.

## Corrections / invariants

- `I(X;M) ≥ H(Y|M)` is false; correct is
  `H(Y|M) ≤ Σh(ε_i)` and `I(X;M) ≥ H(Y) − Σh(ε_i)`.
- Backward certificate needs a nonzero prefix state; arbitrary zero-state
  nonnegative transitions fail (counterexample in `VERIFIED_PROOFS.tex`).
  Fixed-share/positive-column transitions are safe; safe fallback exists.
- Matrix composition is `M_iP = aD_iP + 1(d_iP)`, not `d_i(1^T P)`; operation
  counts are not bit complexity (integer bits grow with t).
- Entropy code bounds need fixed-length or uniquely decodable coding.
- `p_t` is task-sufficient for sign queries, not claimed minimal.
- Never re-ingest the Supermemory store; no tuning on held-out/reserved data.
- Preserve negative results and caches; new run ids for new runs.

## Budget

| item | USD |
|---|---|
| ledger now | **4.4051** |
| historical unlogged estimate | +0.1298 |
| reconciled estimate | **4.5349** |
| remaining to $5 | **≈0.4651** |

Guards unchanged: proxy `GENESIS_LEDGER_CAP=4.70`; direct `BUDGET_USD=4.70`.
Phase-11 spend: 0.0606 (conv-42 v7 run + tiny failed/aborted attempt costs).
Details: `phase11/ledger_phase11.json`.

## Remaining

- Optional, not required: a multi-conversation independent split with a matched
  baseline; a second reader; a local embedding provider benchmark on hardware.
- Do not push ledger past 4.70.  Do not cite mathematical novelty or a
  Supermemory win; both are explicitly disclaimed.

## Pointers

`PHASE_11_HANDOFF.md` · `PHASE_11_ERRATA.md` · `phase11/INDEPENDENT_SPLIT.md` ·
`phase11/LATENCY.md` · `phase11/FAILURES_CONV30.md` · `MATHEMATICAL_CONTRIBUTIONS.tex` ·
`VERIFIED_PROOFS.tex` · `MEMORY_FORMATION_MATHEMATICS.tex` · `NEGATIVE_RESULTS.md`.
