# DEEPSEEK_HANDOFF — independent review and extension of Project Genesis
> **Phase 12 note.** Historical claims here are superseded by
> `PHASE_11_ERRATA.md` / `PHASE_12_ERRATA.md`: the exponential vertex count is
> not a lower bound for independent rectangular boxes; coding/Fano and
> certificate claims need the stated assumptions; no mathematical novelty is
> claimed.

Author: DeepSeek (takeover agent) · 2026-12-15 · branch `deepseek-handoff`
Purpose: everything discovered, implemented, verified or rejected, so Codex can
independently review this work when it returns. Nothing here modifies prior
experimental records.

---

## 0. Preservation and experiment status

- Work preserved on a new branch `deepseek-handoff` (from `master` c18486a).
  Codex's untracked files (NOVELTY_MATRIX.md, RESEARCH_GAPS.md, `architectures/`,
  `competitors/`, `literature/`, `manuscript/`, `mathematics/`, `results/raw/*`,
  `reviews/`, etc.) are left untouched and uncommitted.
- **No experiments are currently running.** The `ollama` server is stopped
  (`server.pid` 85558 is dead; no process on port 11434). The Qwen reader probe
  (protocol 03) is **incomplete**: `results/raw/reader.jsonl` has 150 records,
  last seed 9029 of the planned 9000–9063 (64 episodes). I did not restart or
  duplicate it. It is a small diagnostic with no generalization claim; see §6.
- Local resources: Python 3.15.2, numpy 2.5.5 (no scipy/matplotlib in the active
  interpreter), 16 CPUs, 32 GB RAM. Qwen2.5-0.5B GGUF cached in `.genesis-cache`.

## 1. Independent verification of Codex's work (all reproduced)

- `python3 -B -m unittest discover -s tests` → 7/7 pass.
- Proposition 1 (basic backward == forward action): re-derived and verified
  exhaustively over 9,840 (log, votes, reset) cases. Exact.
- Adversarial counterexample (minimality fails for reachable beliefs):
  reproduced — `decide([old,(9,1)], (1,0)) == (1,2)` for all old rows.
- Paired-alphabet counterexample (rectangular min 5 ≠ paired min 4):
  reproduced — `bounded(...) == (0,5)` while the paired family needs 4.
- The mathematics in `mathematics/*.tex` and the two independent reviews
  (`reviews/mathematics_review.md`, `reviews/adversarial_review.md`) are sound.
  I found no error in the Propositions 1–3 or the worst-case (balanced votes →
  full scan) statement.

Verdict: Codex's recorded results are reproducible and internally consistent.
The central claim — the exact cold-read certificate F reproduces C32's decision
at ~10% of cold reads (90.4% drift / 78.5% MovieLens savings) — is correct but
narrow, as Codex and its reviewers already acknowledged.

## 2. Missing literature (the most important finding)

Codex's register (`literature/paper_database.csv`, 49 sources) missed a **2026
cluster of decision-theoretic memory papers** that directly overlaps the
"decision equivalence under partial replay" thesis. These should be added and
cited; several are concurrent and change the novelty posture.

1. **Lin et al., "The Value of Memory in Language Agents", arXiv:2610.31303**
   (v1 22 Oct 2026, v4 10 Nov 2026). Decision-theoretic account of memory value
   in units of *avoided task loss*; retained/original/realized value; "risk–cost
   frontiers" for recovery and revision; the result that "a pointer with zero
   mutual information about the answer can still reduce the cost of exact
   recovery" (exactly the certificate's read-avoidance). 3,075 questions on
   **LoCoMo, LongMemEval-S, PersonaMem** with two readers — i.e. it already does
   the empirical work RESEARCH_GAPS.md item 2/4 point at. Highest-priority read.
2. **Abbas, Hassani, Awad, "RADE: Risk-Adjusted Deployment Efficiency",
   arXiv:2611.11659** (8 Nov 2026). Framework for routing + memory + escalation;
   "expensive computation should be conditional rather than automatic";
   risk-coverage reporting. This is the *escalation architecture* framing (§5),
   at the framework level (no exact certificate implementation).
3. **Mishra, "A Calculus of Discernment", arXiv:2607.18275** (17 Jun 2026).
   EVoI as decision-change ("value is decision-change, not truth"); non-commuting
   "touches" (order matters); APOHA forgetting ("value of a retained item is the
   counterfactual cost of forgetting it"). Speculative, single-author, but the
   closest conceptual cousin of the sequence-premium idea.
4. **Chen, Choi, Darwiche, "Algorithms and Applications for the Same-Decision
   Probability", JAIR 2015.** Already anticipated by Codex's cite of the IJCAI'13
   SDP, but this one gives the *SDP-gain selection criterion* (which variable to
   observe next), which is the principled version of the escalation trigger.
5. **Qiao et al., "On the Distance from Calibration in Sequential Prediction",
   ICML 2024.** Sequential calibration distance; relevant to §4's margin result.

Implication: Genesis's *framing* (memory value = decision change / avoided loss,
escalation on uncertainty) is shared with concurrent 2026 work. The **specific,
defensible** contribution remains the *exact* backward sign-certificate for the
fixed-share filter and its read counts — a mechanism, not a valuation framework.
Recommend Codex position the paper as an audited exact mechanism, and treat
2610.31303 as the primary comparator for the empirical/valuation side.

## 3. Independent critique of Codex's conclusions

Agree with: the narrow novelty verdict; that warm state dominates cold replay on
a live stream; that F is "reproduce C32 cheaply", not a better learner; that no
LLM-token or wall-clock win follows from row-read savings.

Disagree / extend:

- **Codex never separated "robustness" from "confidence".** The lit review notes
  "same action at 0.51 and 0.99 prompt different verification decisions", but no
  experiment measured whether the *certificate's* worst-case robustness carries
  correctness information beyond the *posterior's* probability. §4 does; the
  answer is **no**.
- **The "full robustness envelope" is exponential, and this is why the field uses
  point + directional certificates — a fact never recorded.** §4 verifies the
  reachable set under Cartesian uncertainty has ~2^{Kt} vertices (not a box).
  This is the rigorous reason bounded.py must stay single-directional, and why a
  "full credal memory" (maintain the whole envelope forward) is infeasible.

## 4. New contributions (implemented and verified)

### 4a. Negative result: the full robustness envelope is exponential

The reachable unnormalized state set S_t = {T D_t … T D_1 · 1 : e_i ∈ [1,R]^K} is
the image of a box under a multi-affine map. Verified vertex counts:

| K | t=1 | t=2 | t=3 |
|---|---|---|---|
| 2 | 4 | 15 | 54 |
| 3 | 8 | 63 | 490 |

S_t fills the box combinatorially (~2^{Kt} vertices), so no O(K)-size forward
summary certifies robustness for *arbitrary* queries. This justifies the
single-directional certificate F (O(K) per query) and rules out a "credal memory"
that maintains the whole envelope. Recorded in `results/statistics/` via the
numbers above (one-off script, not archived as JSONL).

### 4b. Exact single-edit influence certificate — `src/context/influence.py`

**Theorem (informal).** The unnormalized decision score s = d^T M_t … M_1 1 is
multi-linear in the emissions; holding all others fixed it is *exactly linear*
in any single emission e_j:

    s(e_j) = Σ_k I_{j,k} e_{j,k},   I_{j,k} = c_{j,k} · a_{j-1,k},

where a_{j-1} is the forward unnormalized state before event j and c_j is the
backward co-vector just before D_j. No Taylor approximation — the map is linear
because each emission appears once. Hence the exact [min,max] of s as event j
ranges over a box is an O(K) computation given I_j, and `edit_robust` answers
exactly whether *any* edit to event j within [ℓ,u]^K reverses the decision.

Verified exhaustively (`tests/test_influence.py`, 4 tests): influence identity,
exact min/max over the box, robustness == {single mutated action}, and the
multi-edit vertex-scan certificate is sound.

**Correction note (recorded for transparency).** My first version of
`multi_edit_bound` used a triangle-inequality bound over per-coordinate
derivatives at the original point. That bound is *not generally sound* for
multi-affine functions (counterexample: f(x,y)=xy at (0,0) has zero derivatives
but max change 1). An exhaustive search over K=2, n∈{2,3}, all votes and all
edit subsets found no violation for the specific fixed-share structure, but I
could not prove soundness, so I replaced it with an **exact vertex enumeration**
(extrema of a multi-affine map lie at box vertices), sound by construction, with
a cap that declines to certify when the space exceeds 2^16. Whether a cheap
sound bound for the fixed-share structure exists is left as an open question.

This directly targets RESEARCH_GAPS.md item 2 (edits / cold reconstruction) and
the adversarial review's "lazy edit pays 3t−1 reads" observation: an edit's
effect is now exactly localized and certifiable in O(K) per uncertain event.

### 4c. Decision-margin calibration — `experiments/scripts/margin.py`

Question: is the certificate's *worst-case robustness* (certification depth) a
better correctness signal than the filter's *average-case posterior* (|2p−1|)?
Measured per query on the four corpora (protocol 10). Concordance (AUC-style,
O(n log n)) of each signal with correctness:

| corpus | accuracy | depth→correct | confidence→correct | depth/t→correct |
|---|---|---|---|---|
| drift | 0.837 | 0.647 | **0.756** | 0.604 |
| stable | 0.934 | 0.472 | **0.896** | 0.612 |
| xor | 0.503 | 0.501 | 0.500 | 0.499 |
| movies | 0.621 | 0.535 | **0.576** | 0.542 |

(0.5 = no signal; >0.5 = "signal predicts correct".)

**Finding: the posterior probability is a strictly better, monotonically
calibrated correctness signal than the certification depth on every corpus.**
On stable it is very strong (0.896) while depth is slightly anti-predictive
(0.472). The depth signal is *confounded with cold start*: the shallow-depth
bucket (depth<2) is the first-8-steps phase where the filter reads little
because little history exists, and is also wrong (acc ≈ 0.47). Normalizing depth
by history length (depth/t) does not recover the signal.

Implication for the "0.51 vs 0.99" question: for this filter the average-case
posterior *is* the calibrated confidence; the same-decision-probability/certificate
machinery buys **read reduction, not confidence**. This is a clean, novel,
negative measurement.

## 5. Escalation architecture (assessment, not implemented)

The natural synthesis — a two-tier reader that uses F's cheap exact certificate,
trusts it when the posterior is confident (not when depth is shallow, per §4c),
and escalates to full/similarity retrieval otherwise — is framed by RADE
(2611.11659) and the SDP-gain criterion (JAIR'15). Its novel, concrete core
(an *exact* certificate as the escalation trigger) remains unimplemented here.
Recommend it as the next experiment: benchmark certificate-triggered escalation
against fixed-window and full-replay at equal context budget, using §4c's
confidence (posterior) as the trust signal, not the depth.

## 6. What remains

- **Reader probe (protocol 03) is incomplete** (150/64-episode records, last seed
  9029). Restart requires `ollama serve` + the cached Qwen GGUF; ~30–60 min wall
  time for the remaining episodes; the protocol caps at 20 min and reports
  partial. The partial records should be analyzed for any signal (e.g. does the
  certified suffix preserve the "all" answer better than "last8"/"sample"?) even
  if incomplete.
- **Add the §2 papers to `paper_database.csv` / `references.bib`** and update
  NOVELTY_MATRIX.md (the "select by outcomes" row should cite 2610.31303 and
  2607.18275; the escalation row should cite 2611.11659 and JAIR'15 SDP-gain).
- **Re-verify the multi-edit exact range** (exponential) vs the sufficient bound,
  and decide whether the sufficient bound's conservatism matters in practice.
- Scale / direct-token / end-to-end comparison remain untouched (RESEARCH_GAPS 6).

## 7. Files added (this branch)

- `src/context/influence.py` — exact edit-influence certificate.
- `tests/test_influence.py` — 4 exhaustive tests.
- `experiments/scripts/margin.py` — decision-margin calibration (protocol 10).
- `results/raw/margin.jsonl`, `results/statistics/margin.json` — the measurements
  (margin.jsonl raw; aggregation shown in §4c).

All code is pure-Python standard library; no external data beyond the cached
ml-100k (read-only) and the existing generator. No prior records were modified.
