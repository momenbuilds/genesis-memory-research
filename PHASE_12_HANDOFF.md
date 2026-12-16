# PHASE_12_HANDOFF — independent verification and final competitive optimization

Author: DeepSeek (takeover agent) · branch `deepseek-phase12` (from the
Phase-11 tip) · 2026-12-16

## 0. Budget (absolute cap $5)

| item | USD |
|---|---|
| Phase-11 reconciled end | 4.5349 |
| Phase-12 ledger spend (conv-42 hybrid + RAG baselines; local embeddings free) | +0.1646 |
| **ledger now** | **4.5697** |
| historical unlogged MemoryBench estimate (fixed) | +0.1298 |
| **reconciled estimate** | **4.6995** |
| remaining to $5 | ≈ **0.3005** |
| remaining under ledger guard 4.70 | ≈ **0.1303** |

No further paid work was done after the two baselines.  Guard unchanged:
proxy `GENESIS_LEDGER_CAP=4.70`; direct `BUDGET_USD=4.70` (reconciled ceiling
4.8298 < 5.00).  Details: `phase12/ledger_phase12.json`; `phase12/verify_offline.py` checks the baseline and local-embedding records without network.

## 1. P0 correctness

1. **Initial-state bug fixed.**  `backward_transitions` and
   `decide_transitions` now pass `initial` through and test
   `b^T p_0` at exhaustion, not `sum(b)`.  The reproduced case
   `log=[(1,1)]`, `votes=(0,1)`, `T=I`, `p0=[2,1]` now returns `(0,1)`.
   Added exhaustive (K=2,3; t≤3; nonuniform zeros/nonzeros), randomized
   positive-transition, and empty-history tests.  Full suite: **35 tests pass**.  Negative initial states are
   rejected; the safe wrapper falls back to exact forward replay for zero
   initial state or zero-column transitions.
2. **Coding theorem corrected.**  `VERIFIED_PROOFS.tex` no longer says any
   one-shot injective encoding has length ≥ log2|X|.  It requires fixed-length
   or uniquely decodable/prefix-free coding and includes the 1,2,2,3,3
   counterexample (avg 2.2 < log2 5).
3. **Entropy vs bits.**  Fixed-length needs `ceil(log2|Y|)`; optimal prefix
   expected length is in `[H(Y), H(Y)+1)`; block coding approaches H(Y) per
   symbol.  H(Y) is not a literal one-shot bit count.
4. **Future usefulness.**  Removed the false `useful = I(X;Q_future)` claim.
   Questions can be independent of history and still require it (e.g. “what is
   the fifth character of X?”).  The objective is expected task risk; useful
   information is task-conditional (`I(Y_Q;M|Q)` or `I(X;M|Q)` as surrogate).
5. **Bit complexity.**  Bounds now include emission magnitudes:
   `L_t = O(log K + t(log(Kr)+log E))`; state `O(KL_t)` bits, dense matrix
   `O(K^2L_t)` bits.  Operation counts are still separated from bit complexity.
6. **Remaining assumptions audited.**  Coupled robustness can be exponential,
   but independent rectangular boxes have exact two-endpoint extrema (Phase-6
   audit), so that count is not a lower bound for the independent-box model.
   No standard result is presented as novel.  `PHASE_12_ERRATA.md` lists the
   corrections; `PHASE_11_ERRATA.md` remains the earlier errata.
7. **LaTeX compiled.**  Tectonic 0.17 (CPU, no MLX) compiled
   `VERIFIED_PROOFS.tex`, `MEMORY_FORMATION_MATHEMATICS.tex`,
   `MATHEMATICAL_CONTRIBUTIONS.tex`, and wrapped phase4/5/6 derivations.
   PDFs/logs are in `phase12/compiled/`; no undefined references or errors.

## 2. P1 local embedding

Implemented `phase12/local_embedding.py` with ONNX Runtime CPU on the Intel i9
Mac (no Apple Silicon/MLX assumption).  BGE-base uses the exact model/tokenizer
shipped with Supermemory Local; BGE-small and E5-small were downloaded once to
the external model cache.

| model | dim | cold init | batch 419 | warm query | end-to-end | index | all-gold@30 | multi-hop all-gold |
|---|---|---|---|---|---|---|---|---|
| bge-base | 768 | 473 ms | 19.5 s | 17.0 ms | 14.6 ms | 0.080 ms | 14/20 | 4/8 |
| bge-small | 384 | 260 ms | 5.9 s | 4.7 ms | 4.8 ms | 0.093 ms | 14/20 | 3/8 |
| E5-small | 384 | 178 ms | 6.9 s | 6.5 ms | 5.6 ms | 0.078 ms | 14/20 | 4/8 |
| remote small | 1536 | — | — | — | 3–4 s* | 0.11 ms | 15/20 | 4/8 |

`*` archived MemoryBench search mean.  Peak RSS 487 MiB.  Local embeddings are
4.8–14.6 ms vs 3–4 s remote, but lose at least one all-gold@30 question; BGE-small
loses a multi-hop question.  **Not adopted** without a paid reader accuracy
comparison.  Details: `phase12/LOCAL_EMBEDDING.md`.

## 3. P2 matched baseline on conv-42

Completed the missing baselines on the same precommitted 20 questions, same
reader/judge/prompt/searchLimit:

| arm | correct | acc | ctx tokens | temporal | multi-hop | open-domain |
|---|---|---|---|---|---|---|
| v7 dense | 14/20 | 0.70 | 1,504 | 10/11 | 3/5 | 1/4 |
| compact hybrid | 15/20 | 0.75 | 1,522 | 8/11 | 5/5 | 2/4 |
| standard RAG | 15/20 | 0.75 | 8,309 | 11/11 | 3/5 | 1/4 |

Paired: v7 vs hybrid 2–3 (p=1.0), v7 vs RAG 1–2 (p=1.0), hybrid vs RAG 3–3
(p=1.0).  **No v7 advantage on conv-42.**  **Answer: both.**  The conversation is harder for every arm (15/20 best vs
18/20 dev), and v7's dense-only change trades temporal for multi-hop
(3/5 vs hybrid 5/5).  It is not a clean conversation-only story.  Compact hybrid is
the strongest compact arm on this split (15/20 at 1,522 tokens).  No Supermemory
arm: its existing DB covers conv-26/30/41, not conv-42, and re-ingestion is not
affordable.  Details: `phase12/CONV42_BASELINES.md`.

## 4. P3 genuine generalisation

Frozen protocol: `phase12/multi_conversation_protocol.json` and
`MULTI_CONVERSATION_PROTOCOL.md`.  Six untouched conversations
(conv-43/44/47/48/49/50), first 20 questions each, two systems.  Projected
≈$0.72 (two systems; $1.35 with RAG), above the remaining $0.1303 guard.
**Not executed**; no underpowered substitute was run.  `run_multi_protocol.py`
only prints the plan and refuses execution.

## 5. P4 final scientific claims

`phase12/CLAIMS_REGISTER.md` separates established, applied, empirical,
negative and unverified claims, each linked to a proof/test/record.
`phase12/FINAL_MANUSCRIPT_OUTLINE.md` is the final outline.  Strongest defensible
contribution: a matched, audited evaluation showing a Supermemory tie, a
conversation-dependent v7 result (14/20 on conv-42 vs 15/20 hybrid/RAG), correct
boundary mathematics, and preserved negative results — **not** a new retrieval
mechanism, SOTA, or novelty claim.

## 6. Files (Phase 12)

`PHASE_12_HANDOFF.md`, `PHASE_12_ERRATA.md`, `PROJECT_STATE.md`,
`phase12/LOCAL_EMBEDDING.md`, `local_embedding.{py,json}`,
`CONV42_BASELINES.md`, `conv42_baselines.{py,json}`,
`MULTI_CONVERSATION_PROTOCOL.md`, `multi_conversation_protocol.json`,
`run_multi_protocol.py`, `CLAIMS_REGISTER.md`, `FINAL_MANUSCRIPT_OUTLINE.md`,
`ledger_phase12.json`, `compiled/` (PDFs/logs), run logs;
`phase12/memorybench/` (provider cache note, reports); corrected
`VERIFIED_PROOFS.tex`, `MEMORY_FORMATION_MATHEMATICS.tex`,
`MATHEMATICAL_CONTRIBUTIONS.tex`, `src/context/certificate.py`,
`tests/test_certificate_nonnegative.py`, `MATHEMATICAL_CONTRIBUTIONS.tex`,
`NEGATIVE_RESULTS.md`, `MASTER_EXPERIMENT_RESULTS.csv`.

## 7. Honest status

- No further paid work under the guard.  The local embedding speed win is real
  but its retrieval trade-off is not reader-validated; do not deploy on latency
  alone.
- v7 is strong on conv-26/30 and *below* compact hybrid/RAG on conv-42; the
  broader multi-conversation protocol is unverified.
- No SOTA, Supermemory win, universal generalisation, or new mathematical
  theorem is claimed.
