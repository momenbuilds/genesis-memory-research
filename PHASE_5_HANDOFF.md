# PHASE_5_HANDOFF — diagnosis, certificate integration, and what we actually built

> **Phase 11 note.** The mathematical claims in this historical handoff are
> superseded by `PHASE_11_ERRATA.md`: the backward certificate needs the
> nonzero-prefix condition, the Fano display was corrected, and ``not a Genesis
> contribution'' / novelty statements are audited there.

Author: DeepSeek (takeover agent) · 2026-12-15 · branch `deepseek-handoff`

---

## 0. Headline

1. **Why genesis tied hybrid_5 in Phase 4: no Genesis-specific component was
   active.** The Phase-4 "genesis" system was *only* hybrid retrieval (top-8)
   with chronological (date-aware) ordering. The certificate, the adaptive
   transition, the consolidation — none of them touched an answer. "adaptive"
   and "confidence_adaptive" were separate systems and lost.
2. **Failure analysis on the 50 held-out questions:** for strong systems
   retrieval is saturated (gold session in context ≈100%); the remaining errors
   are **multi-answer-session aggregation** (37/50 questions need 2–6 answer
   sessions; hybrid_10 fails 5/37 there vs 0/13 single-session), plus a few
   temporal/aggregation reasoning errors and abstention misses.
3. **New systems on a fresh p5dev (40 q):** multi-query (0.900), certificate
   stopping (0.900), statistical stopping (0.900), hybrid_10 (0.900),
   **CoT-prompt hybrid_10 (0.925, best)**, hybrid_5 (0.875),
   **turn-level retrieval turn_20 (0.850 at 3.5k tokens)**, hybrid_20 (0.825 —
   more context hurts), paid reader (0.850 — did *not* help). No new component
   beats CoT-hybrid on dev; the **certificate did not save tokens** in this
   instantiation (it certified "not relevant" 34/40 → escalated to all 10).
4. **Fresh confirmatory set p5conf (60 unseen questions):** hybrid_10_cot
   **0.950** (57/60; CoT prompt, *not* a Genesis invention), mq_10 0.883,
   hybrid_5/hybrid_10/turn_20 0.867, cert 0.850. CoT gain vs hybrid_10 is
   +8.3pp (6 discordant wins vs 1 loss, sign p=0.125). No Genesis component beat
   hybrid retrieval.
5. **Math:** characterized exactly when the certificate survives adaptive
   transitions: it does for a precomputable nonnegative transition schedule (time gaps)
   under the Phase-11 nonzero-prefix condition; arbitrary zero-state
   nonnegative transitions can fail; it does **not** for causal-past evidence-adaptive
   transitions unless a family bound is used (concrete counterexample), and any
   edit retroactively invalidates certificates. Added hierarchical block-skip
   bound and the non-additive-utility limitation.

## 1. What was active in Phase-4 "genesis" (audit)

| Phase-4 system | retrieval | ordering | stopping | certificate |
|---|---|---|---|---|
| genesis | hybrid top-8 | **chronological** | none | no |
| hybrid_5 / hybrid_10 | hybrid top-k | index order | none | no |
| adaptive | hybrid top-3/8/16 | — | INSUFFICIENT trigger | no |
| confidence_adaptive | hybrid top-3/8/16 | — | self-confidence ≥60 | no |

So genesis = hybrid-with-chronological-ordering. Chronological ordering is the
only Genesis-specific transformation (Phase 3 finding: reset/ordering matters
for temporal questions). On held-out it tied hybrid_5 (both 0.880) and was
below hybrid_10 (0.900); no certificate/decision-layer term could have
contributed because none was called.

### Phase-4 absolute scores (requested)
held-out 50: hybrid_10 45/50, hybrid_5 44/50, genesis 44/50, hybrid_3 42/50,
full 41/50, bm25_5 41/50, adaptive 41/50, dense_5 40/50, confidence_adaptive
37/50, temporal_5 13/50. Dev 30: genesis 26/30, dense_5 25/30, hybrid_5 24/30,
full 24/30, bm25_5 24/30, confidence_adaptive 24/30, adaptive 23/30,
temporal_5 4/30.

## 2. Error analysis — Phase-4 held-out (50 questions)

Failure decomposition (wrong = judge says no). "retrieval_miss" = the single
gold session id not in context; "reasoning" = gold session in context but the
answer is wrong; "abs" = abstention question.

| system | correct | wrong | retrieval_miss | reasoning/extraction | abs |
|---|---|---|---|---|---|
| hybrid_10 | 45/50 | 5 | 0 | 4 | 1 |
| hybrid_5 | 44/50 | 6 | 1 | 4 | 1 |
| genesis | 44/50 | 6 | 0 | 5 | 1 |
| hybrid_3 | 42/50 | 8 | 3 | 5 | 0 |
| full | 41/50 | 9 | 0 | 7 | 2 |
| bm25_5 | 41/50 | 9 | 1 | 7 | 1 |
| adaptive | 41/50 | 9 | 1 | 8 | 0 |
| dense_5 | 40/50 | 10 | 4 | 5 | 1 |
| confidence_adaptive | 37/50 | 13 | 2 | 9 | 2 |
| temporal_5 | 13/50 | 37 | 32 | 4 | 1 |

**Deeper cause of the "reasoning" errors:** LongMemEval questions frequently
require aggregating **multiple answer sessions**. In held-out, 37/50 questions
have >1 answer session (2–6). hybrid_10 fails on 5/37 multi-answer-session
questions and 0/13 single-answer questions. Example failures:
- `gpt4_31ff4165` "how many health-related devices do I use in a day?" (gold 4,
  5 answer sessions) → answered 2 (retrieved only some sessions).
- `a3838d2b` "how many charity events before Run for the Cure?" (gold 4, 6 answer
  sessions) → answered 1.
- `gpt4_372c3eed` total years in formal education (gold 10, 3 answer sessions)
  → computed 8 (missed a piece / arithmetic).
- `gpt4_0a05b494` "who did I meet first" (2 sessions) → wrong date ordering.
- `gpt4_70e84552_abs` (abstention) → fabricated an answer instead of abstaining.

So the failures are: **(a) incomplete evidence coverage on multi-answer-session
questions (counting/aggregation), (b) relative-date reasoning, (c) abstention**.
This says the highest-leverage changes are coverage-aware retrieval for
aggregation questions and temporal/abstention prompting — not finer retrieval of
a single answer.

Coverage@k (all answer sessions in top-k, from cached embeddings):
dev: k=3 0.87, 5 0.90, 10 1.00, 15 1.00 · heldout: 3 0.80, 5 0.84, 10 0.92,
15 0.94, 20 0.96, 30 1.00.

## 3. Phase-5 systems implemented (`experiments/scripts/lmeval_p5.py`)

- `hybrid_k` — session hybrid baseline (re-run on new split).
- `mq_k` — 3 LLM-generated search queries (one free-model call), hybrid union,
  top-k; query-generation tokens counted.
- `turn_k` — fine-grained **turn-level** retrieval (BM25+dense over turns,
  grouped by session with date headers).
- `cert` — **certificate-triggered progressive reading**: hybrid top-10
  candidates; each candidate's best-matching turn snippet is judged relevant
  YES/NO (one call each); votes go through the fixed-share filter (K=2) and the
  exact backward certificate (log ordered worst→best so the scan reads the best
  candidate first). If certified "relevant" → use the `nread` top sessions;
  else escalate to all 10.
- `stat_stop` — statistical stopping baseline (stop when running relevance rate
  < 0.5 after ≥3 votes).
- `det_stop` — deterministic stopping baseline (fixed 5 candidates).
- `hybrid_k_cot` — official LongMemEval CoT prompt variant.
- `hybrid_k_paid` — same context, paid reader `deepseek-v4.1-flash`.

## 4. p5dev (40 fresh questions; dev only — used for design)

| system | acc | mean prompt tok | calls | sessions used |
|---|---|---|---|---|
| hybrid_10_cot | **0.925** | ~27k | 1 | 10 |
| hybrid_10 | 0.900 | 26,861 | 1 | 10 |
| mq_10 | 0.900 | 25,832 | 2 | 10 |
| cert | 0.900 | 25,428 | 11 | 8.8 |
| stat_stop | 0.900 | 11,443 | 11 | 3.4 |
| hybrid_5 | 0.875 | 13,921 | 1 | 5 |
| hybrid_5_cot | 0.875 | ~14k | 1 | 5 |
| det_stop | 0.875 | 15,797 | 11 | 5 |
| hybrid_10_paid | 0.850 | 27k | 1 | 10 |
| turn_20 | 0.850 | **3,482** | 1 | 7.2 |
| hybrid_20 | 0.825 | ~53k | 1 | 20 |
| turn_10 | 0.775 | 1,825 | 1 | 3.8 |

Observations: (1) CoT prompt helps a little (+2.5pp, 1 question); (2) paid
reader does not help on this task; (3) more sessions (k=20) hurts — noise;
(4) turn-level is 8× cheaper (3.5k tokens for 0.85) but loses accuracy;
(5) `mq_10` = hybrid_10; (6) certificate behaviour: certified in 40/40 but
decided "not relevant" 34/40 → escalated to 10 sessions, used 2 sessions only
6/40 (acc 0.833 on those) → **no net token/accuracy gain** in this
instantiation (the LLM relevance votes are sparse/noisy on one-turn snippets, so
the filter's "relevant" state is rarely supported).

## 5. p5conf — fresh confirmatory set (60 questions, never used before)

Frozen before running: hybrid_5, hybrid_10, hybrid_10_cot, mq_10, cert, turn_20
(same reader/embed/judge). Results:

| system | acc | correct | mean prompt tok | sessions | calls |
|---|---|---|---|---|---|
| **hybrid_10_cot** | **0.950** | **57/60** | 27,204 | 10.0 | 1 |
| mq_10 | 0.883 | 53/60 | 25,847 | 10.0 | 2 |
| hybrid_5 | 0.867 | 52/60 | 13,790 | 5.0 | 1 |
| hybrid_10 | 0.867 | 52/60 | 27,004 | 10.0 | 1 |
| turn_20 | 0.867 | 52/60 | **3,474** | 6.2 | 1 |
| cert | 0.850 | 51/60 | 22,616 | 7.6 | 11 |

Paired bootstrap vs hybrid_10_cot (4000 resamples):
- − hybrid_10: **+0.083 [0.000, +0.167]** (6 discordant wins vs 1 loss;
  exact two-sided sign p = 0.125 — suggestive, not significant at 0.05)
- − hybrid_5: +0.083 [0.000, +0.167] (same 6 vs 1)
- − mq_10: +0.067 [−0.017, +0.150]; − cert: +0.100 [+0.017, +0.183];
  − turn_20: +0.083 [0.000, +0.167]

**Attribution (important).** `hybrid_10_cot` uses the *official LongMemEval CoT
prompt* (from the benchmark's own generation script); it is **not** a Genesis
invention. It is the largest single effect in this phase (+8.3pp over the same
retrieval with the non-CoT prompt). `turn_20` achieves 0.867 with only 3.5k
tokens (87% fewer tokens than hybrid_10) — a useful Pareto point but still a
standard turn-level baseline. The certificate system (`cert`) is *worse*
(0.850) and slower (11 calls) because it certifies "not relevant" 42/60 →
escalates to 10 sessions; when it certifies "relevant" it uses only the top-2
sessions (18/60), which hurts multi-answer-session questions. **No
Genesis-specific component beat strong hybrid retrieval on the confirmatory
set.**

The 95.0% figure meets the stretch target *for this reader+prompt+subset*; it is
not comparable to the vendor 94% (different reader, judge, prompts, subset).

## 6. Mathematical results (see `mathematics/phase5_derivations.tex`)

1. **Prop. 2 (precomputable adaptive schedule).** Certificate exact for any
   nonnegative T_i computable from data independent of the emissions
   (e.g. time-gap α_i = 1−e^(−λΔτ)). Fixed share is the special case.
2. **Prop. 3 (family-robust test).** Unknown transition family:
   test sign fixed for all T in family; for the affine family
   T(α)=(1−α)I+α11ᵀ/K it suffices to test α at the two endpoints; also a nonnegative sign-fixed vector (b≥0) before Tᵀ is preserved by any
   nonnegative T; a strict-negative vector needs no zero columns.
3. **Prop. 4 (evidence-dependent adaptation breaks the backward scan).**
   If T_i depends on unread e_{<i}, T_iᵀb is unknown at backward step i. Using a
   nominal T can flip the decision: counterexample K=2, r=32 vs
   α=(1/32,1.0), log=((1,1),(1,9)) → fixed-α decision 0, adaptive decision 1
   (verified by script).
4. **Edits invalidate certificates retroactively** (a certificate depends on the
   log hash + transition schedule).
5. **Prop. 5 (hierarchical block skipping).** Rectangular envelope over an
   unread suffix block gives a coarse block-level certificate: skip a block if
   its endpoint summary cannot flip the sign (cost O(Kb) per block / O(K) if
   summaries cached).
6. **Non-additive utility.** The filter is additive in unnormalized emissions;
   conjunctive/multi-hop evidence utility has complementarity the linear filter
   cannot express — matching the empirical multi-answer-session failures.

## 7. Budget (existing $5 project cap)

Cumulative Experiential Labs spend (ledger): **$0.67** after p5dev (before
p5conf). Embeddings ~$0.28, judge ~$0.06, paid-reader test ~$0.32, free-reader
anomalies ~$0.014. Caches prevent double billing. No new budget was opened.
(If p5conf runs: see ledger at end; still well under $5.)

## 8. WHAT WE ACTUALLY INVENTED

**Previously known.**
- Fixed-share / exponentially weighted mixtures for tracking experts
  (Herbster–Warmuth; Robinson–Herbster 2021).
- Same-decision probability as a stopping and selection criterion
  (Chen, Choi, Darwiche, JAIR 2014; Choi et al. IJCAI 2013).
- Backward inference / sign-based dominance in imprecise HMMs and POMDPs
  (De Bock 2017; de Cooman 2012; Sanner 2010).
- Affine/zonotope abstract interpretation for certified robustness
  (Singh et al. NeurIPS 2018; Mirman et al. ICML 2018).
- Decision-theoretic memory value, cascaded retrieval, adaptive early exit
  (Lin et al. 2610.31303; RADE 2611.11659; BalanceRAG; MiCP; EDAR; RAEE), 2026.

**What we changed (defensible, small).**
1. Applied the same-decision sign test to *skip record fetches* in a specific
   fixed-share filter, in exact integer arithmetic, with a per-query backward
   scan that stops before fetching a row (Proposition 1; verified exact).
2. Derived an **exact single-edit influence identity**: the score is exactly
   linear in each emission, `s(e_j)=Σ_k c_{j,k} a_{j−1,k} e_{j,k}`, hence an
   exact O(K) edit-robustness certificate; verified exhaustively.
3. Sound scalable multi-edit approximations (interval, affine/zonotope,
   symmetric influence) plus an explicit rejected unsound triangle bound.
4. Corrected complexity: rank-one structure does not survive composition;
   segment tree is matvec O(K² log t) with O(K³t) build; sequential matrix
   materialisation O(K²t).
5. Certificate validity for nonnegative adaptive transition schedules
   (precomputable) and the causal-past counterexample; edit invalidation.
6. Empirically: matched-condition LongMemEval-S comparison and the finding that
   remaining errors are multi-answer-session aggregation, not single-answer
   retrieval (coverage@k quantified).

**Experimental evidence supporting it.** 20 unit tests / exhaustive checks;
Phase-2 synthetic 88–91% read reduction at 1.0000 decision agreement; 75–93%
consolidation; Phase-4 held-out hybrid_10 0.90 vs full 0.82; Phase-5 p5dev
cert 0.90 (ties hybrid_10, not better).

**Where it fails.** The certificate does not improve answer accuracy; no
end-to-end LLM guarantee; certificate-based stopping gave no token gain on
LongMemEval (relevance votes sparse → escalation); on public benchmarks no
Genesis component beat strong hybrid retrieval (only chronological ordering
matched it); the linear filter cannot express conjunctive evidence. The largest
effect found in Phase 5 is the official CoT prompt (+8.3pp on the confirmatory
set, hybrid_10_cot 0.950) — not a Genesis contribution.

**Character of the contribution.** *Mathematical*: small but real (exact
single-edit linearity/influence identity; adaptive-transition validity
characterization). *Architectural*: verified prototype of certificate-triggered
progressive reading on synthetic data; public-benchmark harness and failure
taxonomy. *Empirical*: the matched-condition LongMemEval comparison and the
multi-answer-session failure analysis are the strongest new facts. **Not**
established: any measurable advantage over hybrid retrieval on LLMs.

## 9. Supported vs unsupported claims

Supported: the tested systems' accuracies/tokens on the frozen splits; the
certificate theorems; the complexity correction; the failure decomposition.
Unsupported: "Genesis beats hybrid/Supermemory"; certificate token savings on
LongMemEval; any end-to-end LLM guarantee; experiential learning (not reached).
