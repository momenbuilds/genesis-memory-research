# PHASE_4_HANDOFF — competitive validation and corrected mathematics

Author: DeepSeek (takeover agent) · 2026-12-15 · branch `deepseek-handoff`

---

## 1. Independent mathematical audit (P2)

All 20 unit tests pass (`python3 -B -m unittest discover -s tests`). Re-verified:

| item | status | where |
|---|---|---|
| Proposition 1 (backward == forward action) | verified exhaustive | `tests/test_filter.py`, `test_influence.py` |
| Prop 2 (rectangular envelope minimality) | verified; fails for paired alphabet | `tests/test_bounds.py` |
| Prop 3 (majority > 1/2 determines all queries) | verified | `tests/test_majority.py` |
| exact single-edit influence | verified exhaustive | `tests/test_influence.py` |
| multi-edit bounds (interval, influence, affine) sound | verified exhaustive | `tests/test_robust.py` |
| naive triangle bound | rejected (unsound in general) | `src/context/robust.py` |
| certificate-triggered stopping | reproduced (1.0000 agreement) | `results/raw/escalate.jsonl` |
| hierarchical consolidation | reproduced (~75–93% droppable) | `results/raw/consolidate.jsonl` |
| Genesis v2 structured evidence pipeline | controlled task 1.000 acc, 81% reduction | `results/raw/genesis_v2.jsonl` |
| segment-tree reconstruction | verified vs replay | `tests/test_matrix.py` |
| diagonal+rank-one transition | verified rank(M−a·diag(d)) = 1 | `tests/test_matrix.py` |

### 1.1 The O(K² log t) segment-tree claim was imprecise — corrected

Each step is `M_i = T D_i = a D_i + 1 d_iᵀ` (diagonal + rank-1; verified). But the
**composition is dense**: `M^{(i)} = a D_i M^{(i−1)} + d_i(1ᵀ M^{(i−1)})` adds
rank-1 per step, reaching rank K for i ≥ K. So the rank-1 structure does **not**
survive composition.

Corrected costs (full derivation: `mathematics/phase4_derivations.tex`):

| operation | replay | diagonal+rank-1 recurrence | segment tree |
|---|---|---|---|
| one step on a vector | O(K) | O(K) | — |
| full forward state | O(K t) | O(K t) | — |
| materialise full matrix | — | **O(K² t)** | — |
| build tree | — | — | **O(K³ t)** time, O(K² t) space |
| sub-range matrix–vector | O(K t) | — | **O(K² log t)** |
| sub-range full matrix | O(K² t) | — | O(K³ log t) |
| single edit + query | O(K t) | O(K² t) | O(K³ log t) |

- Sequential materialisation is **O(K² t)** (not O(K³ t)) via the rank-1
  recurrence.
- The tree stores **dense** node matrices; build O(K³ t).
- "O(K² log t) edit reconstruction" is only *matrix–vector application on a
  prebuilt tree*; per-edit tree maintenance is O(K³ log t); break-even vs replay
  is t > K² log t (K=12 ⇒ t ≳ 1500), build amortisation needs q ≳ K t / log t.
- Empirical K=12: apply 0.45 ms vs replay 167 ms at t=4096; build at t=512 was
  184 ms. For a single cold query, replay wins.

**Fix applied:** `SegmentTree.apply()` added (matrix–vector, O(K² log t)),
verified against replay for all sub-ranges; the earlier count assumed a matvec
but the code used generic matmul.

## 2. Model access (resolved) and cost accounting

- Go subscription (decision + embedding) hit its 5-hour rolling limit (100%) at
  14:09 and resets 14:55; no text-model endpoints used as general inference.
- **Experiential Labs** (user-authorized) is now the inference provider:
  base `https://api.experientiallabs.ai/v1`, key from `EXPLABS_API_KEY` only.
  - Reader: `deepseek-v4.1-flash-1214-uncensored:free` (1M ctx, free, 0/0).
  - Judge: `deepseek-v4.1-flash` ($0.30/M in, $1.20/M out) — official prompt
    templates, `reasoning_effort:none`.
  - Embeddings: `text-embedding-3-small` ($0.02/M).
- Caching + cost ledger: `src/llm/explabs.py` + `src/llm/cache.py`. Identical
  requests are cached (SHA-256) in `.genesis-cache/llm-cache/`; per-text
  embedding cache; ledger records tokens/cost per call. No credential is written
  to the repo.
- **Spend so far: $0.079** (embeddings $0.061, judge $0.014, one anomalous charged
  `:free` call $0.0047 of 6.0M free-model tokens). Budget cap $5; guard in code.

## 3. LongMemEval-S official harness (P0)

- Dataset: `longmemeval_s_cleaned.json`, sha256
  `d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442`, 500 questions.
  Repo commit `9e0b455f4ef0e2ab8f2e582289761153549043fc`.
- Split (`results/statistics/lmeval_split.json`, seed 20261215): previously-used
  questions 0–19 excluded; **dev=30**, **heldout=50**, question-level disjoint.
  All 500 questions share session IDs (one component), so history overlap cannot
  be eliminated — documented limitation. No duplicate question texts.
- Frozen protocol (`results/statistics/lmeval_protocol.json`): reader/judge/embed
  models, official non-CoT prompt template, session `[date]` headers, 10 systems.
- Harness: `experiments/scripts/lmeval_run.py` (resumable, cached, parallel,
  per-question jsonl), `lmeval_eval.py` (official judge templates, per-type),
  `lmeval_baselines.py` (retrieval recall only). `gold_in_ctx` recorded only for
  analysis, never shown to the model.
- Answer generation never sees `answer_session_ids`, reference answers or the
  judge. `adaptive`/`confidence_adaptive` use only evidence-derived signals.

### 3.1 Dev results (30 questions; reader = free DeepSeek; judge = ds-v4.1-flash)

| system | acc | mean prompt tok | sessions | gold-in-ctx | cost |
|---|---|---|---|---|---|
| genesis (hybrid top-8 chronological) | **0.867** | 20,936 | 8.0 | 100% | $0 |
| dense_5 | 0.833 | 12,717 | 5.0 | 97% | $0 |
| hybrid_5 | 0.800 | 13,537 | 5.0 | 97% | $0 |
| full (all sessions) | 0.800 | 105,242 | 49.1 | 100% | $0 |
| bm25_5 | 0.800 | 13,914 | 5.0 | 93% | $0 |
| confidence_adaptive | 0.800 | 8,679 | 3.0 | 97% | $0 |
| adaptive (expand on INSUFFICIENT) | 0.767 | 15,475 | 4.5 | 100% | ~$0 |
| temporal_5 | 0.133 | 11,215 | 5.0 | 20% | $0 |

Dev observations (design-stage, not confirmatory): (1) retrieval quality is what
matters — temporal-only is useless; (2) full context is no better than top-5; (3)
genesis's chronological ordering of retrieved evidence helps temporal questions
(1.00 vs 0.71); (4) confidence_adaptive is cheapest but loses on temporal (0.86);
(5) adaptive expansion loses because the free reader rarely emits INSUFFICIENT.

## 4. Held-out results (50 questions, frozen protocol)

Reader `deepseek-v4.1-flash-1214-uncensored:free`, judge `deepseek-v4.1-flash`
(official prompt templates), `text-embedding-3-small`. Paired bootstrap (4000
resamples over questions).

| system | acc | mean prompt tok | sessions | gold-in-ctx | cost |
|---|---|---|---|---|---|
| hybrid_10 | **0.900** | 27,193 | 10.0 | 100% | $0 |
| hybrid_5 | 0.880 | 14,548 | 5.0 | 98% | $0 |
| genesis (hybrid-8, chronological) | 0.880 | 22,047 | 8.0 | 100% | $0 |
| hybrid_3 | 0.840 | 8,853 | 3.0 | 94% | ~$0 |
| full context | 0.820 | 105,041 | 47.4 | 100% | $0 |
| bm25_5 | 0.820 | 14,654 | 5.0 | 98% | $0 |
| adaptive (expand on INSUFFICIENT) | 0.820 | 18,511 | 4.9 | 98% | $0 |
| dense_5 | 0.800 | 13,321 | 5.0 | 92% | $0 |
| confidence_adaptive | 0.740 | 9,362 | 3.1 | 96% | $0 |
| temporal_5 | 0.260 | 11,088 | 5.0 | 22% | $0 |

Per-type (acc): all systems ≥ 0.83 on k-update/temporal except temporal_5 and
confidence_adaptive(temporal 0.61); full context is *worse* than retrieval on
multi-session (0.67 vs 0.83) — relevant evidence selection matters more than
receiving everything.

Paired difference vs genesis (mean [95% CI]):
- genesis − full: **+0.060 [0.000, +0.140]**
- genesis − bm25_5: +0.060 [−0.020, +0.140]; − dense_5: +0.080 [−0.020, +0.200]
- genesis − hybrid_5: 0.000 [−0.060, +0.060]; − hybrid_10: −0.020 [−0.060, 0.000]
- genesis − confidence_adaptive: **+0.140 [+0.040, +0.240]**
- genesis − temporal_5: +0.620 [+0.480, +0.740]

**Reading.** On held-out, hybrid retrieval dominates full context on
accuracy-per-token: hybrid_10 = 0.90 at 27k tokens vs full = 0.82 at 105k tokens
(74% fewer tokens, +8 pp). Genesis (chronological top-8 ordering of hybrid
retrieval) is statistically indistinguishable from hybrid_5/hybrid_10, and
significantly better than confidence_adaptive. Adaptive expansion and
confidence-gated adaptation did **not** beat plain hybrid here (the free reader
rarely says INSUFFICIENT / its confidence is poorly calibrated).
`confidence_adaptive` is the cheapest (9.4k tokens) but loses accuracy (0.74).
**No system reaches the 94–95% published Supermemory target; we make no claim of
outperforming it.** Dev → held-out direction: dev overestimated dense_5 and
underestimated hybrid_10; rankings are broadly stable at the top.

**Cost.** Spend for all Phase-4 experiments: **$0.2097** total (1,528 call
events): embeddings $0.1578 (80 questions × 53 sessions × ~3.8k tokens at
$0.02/M), judge $0.0446 (~1,090 judge calls), and $0.0073 on two anomalous
billable `:free` calls out of ~6M free-model tokens (free-tier model is
otherwise $0). All within the $5 cap. At paid reader rates ($0.30/M in) the
input-token cost per question would be: full $0.0315, hybrid_10 $0.0082,
genesis $0.0066, hybrid_5 $0.0044, confidence_adaptive $0.0028, hybrid_3
$0.0027. So hybrid_5/10 give ~75–86% lower base token cost than full with higher
accuracy; the *amortised* retrieval cost is one-time per memory store in a real
deployment (here haystacks are per-question, so embeddings were not shared).

## 5. Genesis v3 — design (not yet benchmarked)

1. **Adaptive transition dynamics (derived, proved).** Replace fixed
   `T` with a nonnegative time-aware `T_i = (1−α_i)I + α_i 11ᵀ/K`,
   `α_i = 1 − e^{−λΔ_i}` where `Δ_i` is the time gap between events; add
   contradiction-driven bumps. **Theorem** (see `phase4_derivations.tex` §D):
   the backward certificate is exact for *any* sequence of nonnegative `T_i`
   (same sign induction). Fixed share is the special case `α_i ≡ 1/r`. This is
   the principled fix for the Phase-3 reset-rate discovery.
2. **Evidence reliability**: `α_i` and the odds can weight direct vs inferred vs
   historical evidence; certificate survives any positive diagonal.
3. **Multi-hypothesis / abstention**: a certificate over an incomplete candidate
   set guarantees only decision stability of that set, not correctness — must be
   reported separately.
4. **Joint context optimization**: order evidence by expected marginal decision
   contribution (influence) rather than similarity alone.

## 6. Certificate → LLM gap (explicit decomposition)

End-to-end answer error ≤ retrieval miss + evidence-extraction error + missing
hypothesis + certificate mis-application + generation error. Only the
certificate term has a formal guarantee (for the fixed numerical decision
function). No end-to-end LLM bound is proved. Stability ≠ confidence ≠ correctness.

## 7. External / published results (separate from our reproduction)

| source | setting | reported |
|---|---|---|
| Supermemory (Nov 2026 run card) | LongMemEval-S, Claude Sonnet 5.5 reader, gpt-4o judge, hybrid top-30 | 94.0% acc, 5,012 avg input tokens, 488 ms median search |
| **this work (held-out)** | 50 q, free DeepSeek V4.1 Flash reader, ds-v4.1-flash judge, different prompts | see §8 |

These are **not** comparable: different reader, judge, prompts, subset. Our
numbers are an independent matched-condition comparison across systems; we do
**not** claim to outperform Supermemory. No direct Mem0/Supermemory integration
was performed (no authorized access/spend).

## 8. Claims — supported vs unsupported

**Supported (with scope):**
- Corrected complexity: step operator diagonal+rank-1; composition dense;
  segment-tree matvec O(K² log t) on a prebuilt O(K³ t)-build tree; sequential
  matrix materialisation O(K² t). Verified in tests + LaTeX.
- Certificate preservation under arbitrary nonnegative adaptive transitions
  (proved; fixed share is a special case).
- Reproducible LongMemEval-S harness (dataset hash, repo commit, frozen split,
  cached, parallel, resumable) and 8 baselines + 2 Genesis variants.
- Held-out (50 q) matched-condition result: hybrid_10 0.90, hybrid_5 0.88,
  genesis 0.88, full 0.82 (paired genesis−full +0.06 [0.00, +0.14]); hybrid
  equals/beats full at 74–86% fewer prompt tokens.
- Full cost accounting: total $0.2097, within the $5 budget; caching prevents
  double billing.

**Unsupported / not done (explicit):**
- No end-to-end guarantee connecting the certificate to a free-text LM answer
  (the decomposition in §6 is conceptual, no bound proved).
- Not competitive with the published Supermemory 94.0% figure; different reader
  (free DeepSeek V4.1 Flash vs Claude Sonnet 5.5), judge (ds-v4.1-flash vs
  gpt-4o), prompts, subset. No claim of superiority.
- No direct Mem0/Supermemory/Letta integration (no authorized access/spend);
  no "Supermemory-inspired" imitation was run.
- Adaptive/confidence-gated retrieval did **not** beat plain hybrid here; the
  free reader's INSUFFICIENT signal and self-confidence are weak.
- Operations performed after seeing dev: system set/hyperparams were frozen
  before held-out; no held-out tuning. Any post-held-out ideas are exploratory.
- Not reached: LongMemEval-V2 / experiential learning, rolling-summary
  baseline, hierarchical-certificate benchmark, Genesis-with-certificate as a
  separate LongMemEval system, Mem0/Zep/Honcho competitors, plots beyond the
  three generated PNGs, `certificate violations` on LongMemEval (certificate is
  only defined for the fixed-share binary decision, not free-text answers).

## 9. Files added (this phase)

`src/llm/{cache,explabs,retrieval}.py`, `src/llm/genesis_v2.py` (Phase 3),
`experiments/scripts/{lmeval_run,lmeval_eval,lmeval_baselines}.py`,
`mathematics/phase4_derivations.tex`, `results/statistics/lmeval_{split,protocol}.json`,
`results/raw/lmeval_*.jsonl`, `tests/test_matrix.py` (+apply, rank-1).

## 10. Reproduce

```
python3 -B -m unittest discover -s tests
python3 -B -m experiments.scripts.lmeval_run dev full,bm25_5,dense_5,hybrid_5,temporal_5,genesis,adaptive,confidence_adaptive
python3 -B -m experiments.scripts.lmeval_eval dev
# held-out: python3 -B -m experiments.scripts.lmeval_run heldout <systems>; then lmeval_eval heldout
```
