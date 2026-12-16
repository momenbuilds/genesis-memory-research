# PROJECT_STATE — Genesis (updated 2026-12-16, Cairo)

Compact resume file. Read this first, then `PHASE_12_HANDOFF.md` and
`phase12/CLAIMS_REGISTER.md`. Historical detail: `PHASE_2..11_HANDOFF.md`.

## Current milestone

**Phase 12 (independent verification, local embeddings, matched baseline,
final consolidation) complete.** Branch `deepseek-phase12` from Phase 11.

### P0 correctness
- Fixed `decide_transitions`/`backward_transitions` initial-state bug: the
  exhaustion test is `b^T p_0`, not `sum(b)`. Reproduced counterexample
  (`log=[(1,1)]`, `votes=(0,1)`, `T=I`, `p0=[2,1]`) now returns 0; exhaustive,
  randomized and empty-history tests added. **35 tests pass** (31 + initial-state
  tests).
- Coding theorem corrected: entropy bound needs fixed-length/uniquely decodable
  codes; one-shot non-prefix distinct codewords can beat `log2|X|` (1,2,2,3,3
  average 2.2 < log2 5). `H(Y)` is an expected/asymptotic rate, not a literal
  one-shot bit count.
- Future usefulness corrected: not `I(X;Q_future)` (questions can be independent
  of history yet require it); primary objective is expected task risk;
  `I(Y_Q;M|Q)`/`I(X;M|Q)` are surrogates.
- Bit complexity includes emission magnitudes:
  `L_t=O(log K + t(log(Kr)+log E))`; state/matrix storage `O(KL_t)`/`O(K^2L_t)`.
- Coupled robustness envelope can be exponential; independent rectangular boxes
  have exact two-endpoint extrema (Phase-6 audit), so no exponential lower bound
  for that model. No novelty claimed for standard results.
- Main LaTeX documents compile (Tectonic): `VERIFIED_PROOFS.pdf`,
  `MEMORY_FORMATION_MATHEMATICS.pdf`, `MATHEMATICAL_CONTRIBUTIONS.pdf`, plus
  wrapped phase4/5/6 PDFs in `phase12/compiled/`.

## Current strongest architecture

**Genesis v7 = dense-only turn retrieval + compact `[date] speaker: text`
rendering + unchanged reader.** See `FINAL_ARCHITECTURE.md`. It is *not* a
universal winner; conversation variance is material.

## Latest results (MemoryBench LoCoMo, matched harness)

| set | v7 dense | compact hybrid | RAG | Supermemory local | ctx tokens v7 |
|---|---|---|---|---|---|
| dev 20 (conv-26) | 18/20 | 14/20 | 10/20 | 16/20 | 1,614 |
| reserved 20 (conv-30) | 18/20 | 15/20 | — | 18/20 | 1,728 |
| pooled dev+res | 36/40 | — | — | 34/40 | — |
| independent conv-42 | 14/20 | **15/20** | **15/20** | not run (no DB) | 1,504 |

- Supermemory matched: pooled 3–1, sign p=0.625; no detectable difference.
- Conv-42: paired v7 vs hybrid 2–3 (p=1.0), vs RAG 1–2 (p=1.0). Hybrid 5/5
  multi-hop; RAG 11/11 temporal; v7 10/11 temporal. **No v7 advantage on the
  third conversation**; compact hybrid is stronger there at 1,522 tokens.
- Multi-conversation protocol frozen (conv-43/44/47/48/49/50, 20 q each, two
  systems) but **not executed**; projected ≈$0.72, above guard.

## Local embeddings (offline, no paid calls)

CPU ONNX bge-base/bge-small/E5-small on the Intel i9:
- end-to-end query 14.6 / 4.8 / 5.6 ms; index 0.08–0.09 ms; remote 3–4 s.
- cold init 0.18–0.47 s; batch 419 turns 5.9–19.5 s; peak RSS 487 MiB.
- all-gold@30 14/20 for all local vs 15/20 remote small; bge-small loses a
  multi-hop question. **Not adopted** without reader-accuracy comparison.
  `phase12/LOCAL_EMBEDDING.md`.

## Corrections / invariants

- Initial-state bug fixed; use `b^T p_0` at exhaustion.
- Backward strict-negative exit needs a nonzero prefix state; zero-state
  counterexample preserved; positive-column/fixed-share safe; exact fallback.
- Fano: `H(Y|M)≤Σh(ε_i)`, `I(X;M)≥H(Y)−Σh(ε_i)`; old reverse inequality false.
- Matrix: `M_iP=aD_iP+1(d_iP)`; operation counts ≠ bit complexity.
- Coding: fixed-length/uniquely decodable; entropy is not a one-shot bit count.
- No novelty/SOTA/Supermemory-win claims. Preserve negative results.

## Budget

| item | USD |
|---|---|
| ledger now | **4.5697** |
| historical unlogged estimate | +0.1298 |
| reconciled estimate | **4.6995** |
| remaining to $5 | **≈0.3005** |
| remaining under ledger guard 4.70 | **≈0.1303** |

Phase-12 spend: 0.1646 (two conv-42 baselines + tiny attempts; local embeddings
free). **No further paid work under the guard.** Details:
`phase12/ledger_phase12.json`.

## Remaining

- No required paid work. Optional if a new budget is authorised: the frozen
  multi-conversation protocol, or a local-embedding reader-accuracy comparison.
- Do not run a 2-conversation pilot and call it generalisation; do not exceed
  ledger 4.70.

## Pointers

`PHASE_12_HANDOFF.md` · `phase12/CLAIMS_REGISTER.md` ·
`phase12/FINAL_MANUSCRIPT_OUTLINE.md` · `phase12/CONV42_BASELINES.md` ·
`phase12/LOCAL_EMBEDDING.md` · `phase12/MULTI_CONVERSATION_PROTOCOL.md` ·
`phase12/compiled/` · `PHASE_11_ERRATA.md` · `NEGATIVE_RESULTS.md`.
