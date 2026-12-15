# Phase 6 independent mathematics audit

**Reject the existing theorem statements as written.** Retain the conditional results in [corrected LaTeX](../mathematics/phase6_audit.tex). Earlier handoffs remain unchanged. This audit concerns a deterministic numerical reader exclusively.

## Most consequential correction

Phase 2's exponential requirement and hardness assertion do not apply to the stated independent emission boxes. [Phase 1 Proposition 2](../mathematics/proofs.tex) already gives the argument. Make each known diagonal an interval of width zero and propagate the two signed endpoints backward. Each transition has nonnegative entries, so the jointly attained lower vector maps to a jointly attained lower vector. Fresh independent factors can minimize all coordinates at once. Thus arbitrary edited positions have exact extrema in one backward pass. The implementation in [bounded.py](../src/context/bounded.py) uses early sign exits and a common cap. Use [bounds in the audit](phase6_verify.py) for actual extrema. No novelty claim.

[Protocol](phase6_protocol.md) · [audit output](phase6_math.json) · [original records](../results/raw/editcert.jsonl) · [generator](../experiments/scripts/editcert.py). Exact range matched every vertex comparison in 1,984 small cases. Reconstructed every saved nominal score and every uncapped exact interval. The following counts out of 40 are invariant decisions under the specified boxes.

| Stream label | One row | Two rows | Three rows |
|---|---:|---:|---:|
| drift | 38 | 36 | 34 |
| stable | 40 | 37 | 33 |
| xor | 40 | 29 | 28 |

The [generator](../benchmarks/generators/stream.py) switches at step 37 but these streams contain only 32 events. Drift and stable therefore reuse identical trajectories, with differing random edit locations. The vote query is the final ingested example. This tests algebraic invariance only. Complement pairs in real emissions also violate independent box structure. Phase 2's reported affine rate cannot be recovered from these records, which do not store affine outputs.

## Failures and boundaries

* [Single edit](../src/context/influence.py) is exact for raw scores with fixed transition schedule. Its function rebuilds all influences, making one uncached call linear in history. Preserving the old decision also requires an in-box original or explicit sign comparison. A normalized posterior and the decision are generally nonlinear.
* [Robust code](../src/context/robust.py) underestimates the range even for this filter with the rejected naive formula. For two all-one rows, votes (1,1), reset 32 and two [1,9] boxes the upper bound is 139264 versus 663552. With boxes [1,9] then [1,2], influence_bound returns upper 90112 versus 147456 because it uses the current upper limit for earlier rows. Both examples disprove range containment. Neither demonstrates a false action. [Affine code](../src/context/affine.py) lacks directed rounding. Seventeen (9,9) rows, votes (1,1) and first row [1,9] lose containment in binary floating point. All three witnesses are archived in the audit JSON.
* [Phase 5](../mathematics/phase5_derivations.tex) Props. 1–3 need nonvanishing prefixes for strict negativity. For evidence-dependent schedules a nominal replacement can fail. Take two rows (1,1) then (1,9), votes (1,0), and final reset probability one if the first row is neutral, otherwise 1/32. The realized decision is one **by tie** versus nominal zero. A strict alternative uses three coordinates, rows (1,1,1) and (1,1,9), votes (1,1,0) and the analogous rule. Nominal score is negative and full reset positive. Precomputed schedules cost metadata reads. One counterexample establishes no impossibility theorem.
* Editing an unread prefix preserves a suffix sign certificate if prefix mass remains nonzero and the tested suffix operators stay fixed. Whole-log invalidation is a conservative policy. A skipped internal block with an unknown preceding state needs componentwise sign or propagation to that state. A sum test assumes a uniform preceding state. No generic constant-size reusable endpoint summary or monotone raw score width in block length has been demonstrated.
* [Phase 4](../mathematics/phase4_derivations.tex) reverses the outer product and drops a scale. [Code](../src/context/matrix.py) computes step matrices correctly, but compose actually loops over dense products. Tree apply supports a hypothetical edit via two range applications. No persistent update method exists. Build amortization requires q times the measured per-query saving to exceed build cost. The previous universal threshold is unsupported.

## Prior art and reproduction

Related mechanisms include [imprecise Markov trees §9.1](https://arxiv.org/pdf/1008.2514), [weighted automata and semirings](https://cs.nyu.edu/~mohri/pub/hwa.pdf), [associative HMM scans](https://arxiv.org/pdf/2102.05743), [dynamic word products](https://tidsskrift.dk/daimipb/article/view/6755) and [affine arithmetic](https://doi.org/10.5540/tema.2003.04.03.0297). The chain is a weighted linear representation over real arithmetic with a signed terminal functional. Order preservation uses the nonnegative operators specifically. These partial readings support established antecedents, without claiming equivalence of uncertainty models or priority.

From the repository root, Python standard library only. Audit rows store mode, seed, edited zero-based positions, lower score and upper score.

```sh
python3 -B -m unittest discover -s tests
python3 -B -m reviews.phase6_verify > /tmp/phase6-recheck.json
cmp reviews/phase6_math.json /tmp/phase6-recheck.json
```
