# Paper outline — Project Genesis (Phases 1–9)

**Working title.** *When can a memory reader stop? Exact decision certificates,
what they do and do not buy, and a turn-level memory that matches hybrid
retrieval at a fraction of the tokens.*

## Abstract (draft claim set)
We study memory for language agents as a decision problem. For a fixed-share
reader we give an exact backward sign certificate that skips unread records
without changing the decision; we prove an exact single-edit influence identity
and characterise when the certificate survives adaptive transitions (nonnegative
precomputable schedules yes; causal-past evidence-dependent schedules no).
We map the scaling (rank-one steps, dense compositions, segment-tree costs) and
give sound multi-edit bounds plus refused ones. On LongMemEval-S and LoCoMo we
measure matched-condition comparisons: turn-level evidence with compact
rendering matches full/hybrid accuracy at ~75–87% fewer reader tokens; a CoT
prompt with hybrid retrieval reaches 95.0% on a fresh confirmatory subset; a
turn-level gold-evidence diagnostic shows the remaining multi-hop failure is
turn recall, not reasoning; dense-only turn retrieval (v7) lifts multi-hop from
3/8 to 7/8 on dev and 2/6 to 4/6 on reserved. We analyse the self-hosted
Supermemory memory store (1,221 memories) on what it keeps and drops. We report
many negative results (certificates do not give correctness; adaptive,
executable and interactive memory mechanisms do not beat simple baselines).

## Sections
1. **Introduction** — memory as a decision problem; what "decision equivalence"
   does and does not imply; contributions; explicit non-claims.
2. **Setting and related work** — fixed-share / EWA tracking; SDP (Chen–Choi–
   Darwiche 2014); imprecise HMM backward inference; zonotope abstract
   interpretation; decision-theoretic memory value; cascaded retrieval; LoCoMo,
   LongMemEval, MemoryBench, Supermemory.
3. **The certificate** — Prop. 1 (backward sign test, nonzero-prefix condition; zero-state
   counterexample for arbitrary nonnegative transitions), Prop. 2 (rectangular suffix minimality), Prop. 3 (majority),
   worst case; the paired-alphabet counterexample.
4. **Edited memories** — exact single-edit influence identity; multi-edit:
   interval / affine / symmetric influence bounds, rejection of the triangle
   bound; coupled full envelope can be exponential, independent boxes exact.
5. **Adaptive and edited transitions** — precomputable schedules; causal-past
   counterexample; family-robust test; edit invalidation; block skipping.
6. **Memory formation theory** — impossibility of universal lossless question
   compression; finite query-family task-sufficiency + the corrected Fano bound;
   certificate-suffix union (positive-transition caveat);
   rate-distortion hierarchy; recoverable compression; expected usefulness;
   interference.
7. **Systems** — turn-level memory, compact rendering; Genesis v5→v7; the
   formatting-vs-selection ablation; dense-only retrieval; evidence ledger and
   two-pass prototypes (negative).
8. **Experiments** — LongMemEval-S (dev 30, held-out 50, confirmatory 60/48);
   LoCoMo pilot 18; MemoryBench LoCoMo 20 dev + 20 reserved; Supermemory local;
   identity uncertainty; coding-agent memory study; receipts/costs.
9. **Failure analysis** — multi-answer-session aggregation; turn-level recall;
   gold-evidence oracle; failure taxonomy.
10. **Competitive comparison** — matched table vs vendor-reported table;
    limitations.
11. **Negative results** — table.
12. **Limitations and future work** — small n; one reader/judge; no hosted
    Supermemory; v7-vs-Supermemory matched run; multi-pass aggregation.
13. **Appendix** — proofs, counterexamples, reproducibility, cost ledger.

## Figures
- Fig. 1: accuracy vs reader context tokens (MemoryBench + LongMemEval systems).
- Fig. 2: formatting ablation and v6/v7 accuracy (dev & reserved).
- Fig. 3: reasoning diagnostic arms (full / gold oracle / two_pass / ledger).
- Fig. 4: turn-level gold recall by ranker (hybrid vs dense; small vs large).

## Tables
- T1: certificate propositions & status (established/ours/negative).
- T2: MemoryBench matched comparison.
- T3: LongMemEval-S confirmatory.
- T4: Supermemory extraction-quality statistics.
- T5: negative results.
