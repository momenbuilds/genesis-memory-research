# PHASE_2_HANDOFF — Certified Adaptive Context and Memory

Author: DeepSeek (takeover agent) · 2026-12-15 · branch `deepseek-handoff`
Scope: transforming the Phase-1 exact-decision certificate into a scalable,
verifiable memory/context architecture, and its honest limits.

---

## 0. What was done, and the headline results

1. **Scalable multi-edit certification** — four approaches derived, implemented,
   and verified (`src/context/robust.py`, `src/context/affine.py`), plus one
   rejected bound. All sound methods are property-tested against exact vertex
   enumeration.
2. **Certified-adaptive-context escalation layer** (`src/context/escalate.py`) —
   a two-tier reader that progressively reads a log and stops the instant
   additional admissible evidence cannot reverse the decision. Benchmarked on
   drift/stable/xor/MovieLens (`experiments/scripts/escalate.py`).
3. **Incremental-update analysis** — negative result: the fixed-share filter's
   dense transition admits no sublinear incremental certificate update.
4. **LM probe status** — the Qwen reader probe (protocol 03) is incomplete AND
   the available model (Qwen2.5-0.5B) is at chance accuracy on every condition,
   so it cannot support any transfer claim (see §6). This is a genuine resource
   limitation, not an abandoned experiment.
5. **Literature** — positioned the certificate against the 2026 cascaded-RAG /
   anytime-inference literature and the zonotope/affine-arithmetic abstract
   interpretation literature.

### Headline numbers (exact, reproducible, synthetic corpora)

| corpus | context reduction (cert vs full) | decision agreement | cert escalation rate |
|---|---|---|---|
| drift | 90.4% | 1.0000 | 5.2% |
| stable | 90.7% | 1.0000 | 5.2% |
| xor | 88.3% | 1.0000 | 6.4% |
| MovieLens | 78.5% | 1.0000 | 22.0% |

The certificate **guarantees** identical decisions to full replay (Proposition 1)
while reading ~10–15 of ~127 rows (drift/stable/xor) or ~10.6 of ~49 (movies).
Confidence-thresholding achieves comparable reduction but with **no guarantee**.

---

## 1. The core mathematical object (three levels)

The reader is a fixed-share filter over K procedures. At each step an emission
row `e_i` gives each agreeing procedure weight `R=9`, others weight `1`; the
state is mixed by `T = K(r-1) I + 11^T /(Kr)` with uniform reset `1/r=1/32`.
For a binary query with votes `v`, the decision is the sign of the score

    s = d^T · (T D_t)(T D_{t-1}) ... (T D_1) · 1 ,   d = 2v - 1 ,

where `D_i = diag(e_i)`. All quantities are unnormalized positive integers, so
the sign (and only the sign) matters.

### Complete beginner
Think of a committee of K experts voting 0 or 1. After each round we remember a
weight for each expert (experts who were right get heavier). To answer a new
question we take the weighted vote and see which side is heavier. The "score" is
just "heaviness of YES minus heaviness of NO". Now suppose you forgot some
rounds of history. The certificate asks: "even if I fill in those forgotten
rounds with any of the allowed values, is YES still always heavier than NO (or
vice-versa)?" If yes, you may stop remembering — the answer cannot change.

### Software engineer
The score is a *multi-affine* function of the emissions: it is a sum of products
where each scalar `e_{i,k}` appears at most once (each sits in its own diagonal
`D_i`). Holding all other events fixed, `s` is **exactly linear** in any single
emission `e_j`:

    s(e_j) = sum_k I_{j,k} · e_{j,k},   I_{j,k} = c_{j,k} · a_{j-1,k},

where `a_{j-1}` is the forward (left) state before event `j` and `c_j` the
backward (right) co-vector just before `D_j`. This is reverse-mode automatic
differentiation, but with *zero* truncation error because the map is linear in
each variable. Hence a single edit's effect is exactly `O(K)`.

### Academic researcher
The exact range of a multi-affine function over a box is attained at box
vertices and is #P-hard in the number of free variables in general (each event
couples to others through the dense `T`). Therefore:

- **Single edit (m=1):** exact, `O(K)` (linearity). `src/context/influence.py`.
- **Multiple edits (m≥2):** exact requires `2^{mK}` vertex checks; sound
  polynomial-time over-approximations are the scalable tool. Three are provided
  and one rejected (§2).

The monotonicity fact that makes one bound tight: every entry of the forward
state is a polynomial in the emissions with nonnegative coefficients (T has
nonnegative entries, D positive, start positive), so `a_{j-1,k}` is monotone
nondecreasing in each emission — its max over `[lo,hi]` is at the all-`hi` corner.

---

## 2. Four multi-edit approaches, and one rejection

All verified sound by exhaustive small-case enumeration against exact vertex
range (1984 cases), and never false-certify.

| # | Method | Sound | Cost | Tightness (m=1, K=8) | Certifies (drift, K=8, m∈{1,2,3}) |
|---|---|---|---|---|---|
| A | exact vertex enumeration | yes (exact) | 2^{mK} | 1.00× | ~32%* |
| B | interval arithmetic (forward) | yes | O(tK) | 1.14× | 15.8% |
| C | symmetric influence bound (telescoping + monotone `a`) | yes | O(m t K) | 2.00× | 21.7% |
| D | affine arithmetic (zonotope) | yes | O(t K² m) | — | **27.5%** |
| ✗ | naive triangle bound (influence at e0) | **no** | O(tK) | — | — |

\* exact is capped at 2^10 vertices in the K=8 benchmark, so it only resolves m=1.

**A. Exact vertex enumeration** (`vertex_range`). Extrema of a multi-affine map
lie at box vertices; enumerate `2^{mK}` and return the true min/max. Sound and
exact; infeasible for m≥2 at K=8.

**B. Interval arithmetic** (`interval_range`). Run the forward recurrence on
[lo,hi] boxes per coordinate. Sound because T and the diagonals are monotone
nonnegative. Loses all correlation → very loose for m≥2 (certifies 0%).

**C. Symmetric influence bound** (`influence_bound`). Telescoping the exact
single-event linearity and bounding `|I_{j,k}| ≤ |c_{j,k}| · a_{j-1,k}^{(hi)}`
(monotone `a`). Sound, O(m t K). Symmetric around s0, so 2× wider than exact
for m=1, but certifies more than interval (21.7% vs 15.8%).

**D. Affine arithmetic / zonotope** (`affine_range`). Represent each coordinate
as `c + Σ_s v_s ε_s + err` with shared noise symbols `ε_s∈[-1,1]` and a rounded
remainder absorbing dropped quadratic terms. This is the zonotope abstract
domain of Singh et al. (NeurIPS 2018) / Mirman et al. (ICML 2018), applied here
to the filter. **Best scalable sound bound** (27.5% vs 21.7%/15.8%).

**Rejected: naive triangle bound.** Uses influence coefficients evaluated
entirely at the original point, which under-estimates the worst case when edits
interact. The generic counterexample `f(x,y)=xy` at `(0,0)` has zero derivatives
but maximal change, invalidating the argument form. An exhaustive search over
K=2..3, n≤4, all votes and edit subsets found no violation of the *specific*
filter, but soundness could not be proved, so it is rejected as a certificate.
(Whether a cheap sound bound exploiting the filter's exact structure exists is
an open question worth a dedicated proof attempt.)

**Correctness of the monotone bound, precisely.** For uncertain events
`j_1<...<j_m`, order the telescoping so that event `j_r` is varied with earlier
events at their new values and later events at their old values `e0`. Then
`s(e)-s(e0) = Σ_r Σ_k c_{j_r,k} a_{j_r-1,k}^{(path)}(e_{j_r,k}-e0_{j_r,k})`
exactly, where `c_{j_r}` depends only on later events (fixed at e0) and
`a_{j_r-1}` only on earlier events (bounded above by the all-hi corner by
monotonicity). Taking absolute values yields the sound symmetric bound.

---

## 3. Incremental certificate updates — negative result

- The warm forward state updates in `O(K)` per new event (already warm).
- The backward co-vectors update as `c_j^{(t+1)} = D_{t+1} T c_j^{(t)}`, `O(K)`
  each, so `O(Kt)` per new event — **no sublinear update**.
- Root cause: `T = K(r-1)I + 11^T` is dense (rank K), so the composition
  `M_t...M_1` is dense and there is no sparsity/tree structure to exploit.
  Sublinear incremental certificates would require a transition with bounded
  composition width (e.g. a sparse graph), not the fixed-share reset.

Implication: the warm point state is the correct incremental representation;
the certificate is a **cold-reconstruction** tool (after invalidation/restart),
not an incremental index. This matches the Phase-1 finding that warm state
dominates cold replay on a live stream.

---

## 4. The escalation architecture

`src/context/escalate.py` packages the certificate as a model-independent outer
memory layer:

1. `observe(votes, observed)` appends the emission and updates the warm state.
2. `answer(votes)` returns `(decision, posterior, rows_read, escalated)` via the
   progressive backward certificate.

`escalated=True` means no suffix certified (the decision is knife-edge); a
deployment would then verify, escalate to a stronger reader, or ask.

Results (§0 table): **88–91% context reduction with 1.0000 decision agreement**
on drift/stable/xor; 78.5% on MovieLens. The escalation rate is 5–22%. This is
the "50–80% reduction with zero violations" target, achieved on the synthetic
corpora and stated strictly as a *decision-stability* guarantee (not accuracy).

### Honest limit
Because the certificate reproduces the fixed-share reader exactly, its accuracy
ceiling is that reader's accuracy (drift 0.837, stable 0.934, xor 0.503,
movies 0.621). It does **not** make the reader smarter; it makes it cheap and
provably decision-preserving. Improving accuracy requires escalating to a
*better* reader on knife-edge queries, which is corpus-dependent and not yet
implemented. This is exactly the Phase-1 negative calibration result restated:
the certificate guarantees *stability*, not *correctness*.

### Hierarchical memory (consolidation) — protocol 13
`experiments/scripts/consolidate.py` measures *permanent* reduction: for a
workload of q queries at a fixed snapshot, how many rows are provably droppable
(the certificate never reads them for any query). Dropping them cannot change
any decision (verified agreement 1.0000).

| corpus | q=1 | q=4 | q=16 | q=64 |
|---|---|---|---|---|
| drift | 91.1% | 87.0% | 86.6% | 86.0% |
| stable | 92.6% | 89.2% | 88.3% | 88.3% |
| xor | 86.6% | 83.2% | 78.3% | 75.1% |

So a hierarchical store can **permanently compress/ignore 75–93% of memories**
with a guaranteed zero decision impact for the workload, and the certificate
identifies exactly which rows these are (the "ignore/consolidate" decision,
item 6). xor consolidates least because its decisions are knife-edge. Caveat:
droppability is workload-relative — a genuinely new query can need a row that
all prior queries skipped.

---

## 5. Novelty and prior art (literature)

**Certified robustness / abstract interpretation.** The zonotope and
interval/affine domains used in §2 are established (Singh et al., *Fast and
Effective Robustness Certification*, NeurIPS 2018; Mirman et al., *Differentiable
Abstract Interpretation*, ICML 2018; Gehr et al., *AI2*, S&P 2018). The Phase-2
contribution is the *application* to a fixed-share memory filter's decision score
under edits, not the domain.

**Adaptive/cascaded retrieval (active 2026 area, close to the escalation idea):**
- BalanceRAG (Findings of EMNLP 2026) — cascaded RAG, joint risk calibration,
  escalate when uncertain.
- MiCP (arXiv:2604.01413) — conformal prediction for multi-turn RAG stopping.
- EDAR (arXiv:2609.35831) — entropy router between RAG and long-context,
  70.7% token reduction, 97.4% accuracy retention.
- RAEE (ICLR 2026) — retrieval-augmented early exit.
- Compute-Matched Depth Routing (2026) — anytime LLM inference with confidence
  routing.

**Positioning.** These use *statistical* triggers (predictive entropy, conformal
thresholds, learned confidence). This work provides a *deterministic* trigger —
the exact certificate — with a scoped guarantee ("no admissible continuation of
history reverses the decision under the filter assumptions"). The two are
complementary: statistical triggers address correctness risk; the certificate
addresses decision-stability. A defensible claim is therefore **not** "better
than Supermemory/BalanceRAG" but "a provable, assumption-scoped stopping
condition that statistical routers do not provide".

---

## 6. LM experiments — status and honest assessment

The Qwen2.5-0.5B reader probe (protocol 03) is incomplete (150 records, 30 of 64
episodes, last seed 9029) and the Ollama server is stopped. Analysis of the 30
complete episodes:

| condition | accuracy | valid | agrees with "all" | mean input tokens |
|---|---|---|---|---|
| none | 0.500 | 1.00 | 0.433 | 62 |
| all | 0.533 | 1.00 | 1.000 | 574 |
| last8 | 0.467 | 1.00 | 0.933 | 126 |
| suffix | 0.467 | 1.00 | 0.933 | 132 |
| sample | 0.500 | 0.97 | 1.000 | 132 |

**Assessment.** Accuracy is at chance on every condition (0.47–0.53), so the
model is uninformative — the protocol's own warning ("a constant or invalid
model is uninformative even at perfect agreement") applies. The only weak signal
is that the certified suffix induces the same answer as full context 93% of the
time at 4.3× fewer tokens, but with a chance-level reader this cannot establish
transfer. **Decision: do not restart the probe.** A stronger free local model is
not available and paid models are not authorized; completing 34 more episodes on
a chance-level reader adds no scientific value. This is the genuine resource
limitation. Any LM/transfer/Supermemory claim is therefore **not made**.

Recommended path for a future phase with a capable model: rerun protocol 03
with a stronger reader, then measure end-to-end tokens/accuracy on a small
LongMemEval-S / LoCoMo subset (the corpora used by Lin et al., 2610.31303, and
already audited by Codex in `benchmarks/public/`).

---

## 7. Files added (this branch)

- `src/context/robust.py` — exact vertex, interval, influence, naive-triangle (rejected).
- `src/context/affine.py` — affine-arithmetic (zonotope) sound range.
- `src/context/escalate.py` — certified-adaptive-context layer.
- `experiments/scripts/editcert.py` — multi-edit certifiability/tightness benchmark (protocol 11).
- `experiments/scripts/escalate.py` — escalation benchmark (protocol 12).
- `tests/test_robust.py` — soundness/tightness/rejection tests (exhaustive small cases).
- `results/raw/{editcert,escalate}.jsonl`, `results/statistics/margin.json`.

All code is pure-Python standard library; all results are exact integer
arithmetic (no floats except the affine domain, whose roundings are sound by
construction). 15 unit tests pass. No prior records were modified.

## 8. Unresolved questions

1. Can a cheap *sound* bound that exploits the fixed-share structure exactly be
   proved? (The naive triangle bound is empirically conservative here but not
   provably sound; see §2.)
2. Tightness gap: affine certifies only 27% of m∈{1,2,3} edits at K=8 — is a
   branch-and-bound (split the widest uncertain interval) worth the cost?
3. The escalation ceiling (reader accuracy) is untouched: implement and evaluate
   corpus-agnostic escalation to a better reader.
4. Real-LM evaluation with a capable model (blocked: no strong free local model,
   no authorized spend).
5. Dependence between edits and correct handling of *point* (not box) edits —
   point edits are exact via replay but a cheaper exact certificate is open.

## 9. Commit history (this phase)

`218a4b6` multi-edit certificates · `0ee0b1f` soundness fix · `0a1ca92` params ·
`600ec80` influence + margin + handoff (Phase 1).
