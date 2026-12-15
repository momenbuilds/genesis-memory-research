# Adversarial report · independent review of protocols 01–03

**Recommendation — reject the broad memory-architecture claim.** Retain a preliminary contribution about avoiding some work when reconstructing one binary decision from an uncached log. Confidence is high for the algebra and moderate for the empirical audit. I reviewed the experiment code and records while protocol 03 was in progress. I did not develop the proposed replay mechanism. I ran the separate lexical pilots, so those pilots are outside the independent review.

## 1. Novelty is narrower than the proposed framing

Working backward through a hidden-state process resembles ordinary [backward inference](https://cs.brown.edu/courses/csci1810/fall-2024/resources/ch4_readings/A%20tutorial%20on%20hidden%20markov%20models.pdf#page=7). Testing the sign of every coordinate to decide dominance over every possible belief is the finite-state version of [pointwise dominance in POMDPs, Eq. 17](https://cdn.aaai.org/ojs/7747/7747-13-11276-1-2-20201228.pdf#page=6). The candidate contribution is the particular application of these known operations to stopping a backward scan before fetching an emission, with the corresponding read counts. The search does not establish priority even for this application. Position the contribution as an evaluated engineering adaptation pending a stronger comparison to robust filtering, exact inference and finite-memory prediction.

## 2. The certificate is sufficient. Minimality fails under the experimental assumptions.

In the [implementation](../src/context/certificate.py), the forward operator for one observation is a symmetric reset matrix T times a positive diagonal D. The adjoint is DT. Hence the sign test before applying D is valid, and a nonnegative vector certifies action 1 even at a tie. Strict negativity certifies 0. If no early exit occurs, the component sum is correct for the specified uniform initial weights. Keep the guarantee restricted to the specified binary action, positive emissions, valid transition, matching dimensions, tie rule and exact arithmetic. It supplies neither a probability nor a new state for the next task. Strictly positive reachable beliefs could even accept some nonpositive vectors with one strictly negative entry.

**Counterexample.** Use two experts, reset denominator 32, votes (1,0), two rows, newest (9,1). After processing the newest row and applying T for the oldest, the vector is (35092, −3348). Mixed signs force a read of the oldest. For any admissible oldest likelihood in [1,9] per coordinate, and the known uniform initial weights, the final signed score is at least 35092 − 9 × 3348 = 4960. One row already suffices. This disproves shortest-suffix optimality for the bounded, reachable model, while leaving the arbitrary-belief guarantee intact. Reproduce in the repository root.

```sh
python3 -B - <<'PY'
from src.context.certificate import decide
from src.memory.filter import replay
for old in [(1,1),(1,9),(9,1),(9,9)]:
    log = [old,(9,1)]
    assert decide(log,(1,0)) == (1,2)
    assert replay(log,(1,0))[0] == 1
PY
```

A bounded-likelihood refinement would need a fresh evaluation. Do not tune it on protocol 02 and reuse the same observations for a new confirmatory claim. Include an ambiguous sequence requiring a full scan and account for growing integer bit lengths.

## 3. The strongest system baseline is warm state

[Protocol 02](../experiments/protocols/02_replay.md) compares with full cold replay. [Raw records](../results/raw/confirm.jsonl) and [statistics](../results/statistics/confirm.json) support its narrow criterion. Reported savings are 90.40% on drift and 78.55% on MovieLens, with lower cluster bounds above 50%. The denominator is the sum of every prefix length. A forward state maintained once per event requires zero past-row reads per new query. Even a checkpoint every few events can beat the proposed scan with additional storage. The study never established that a cold log without a valid checkpoint is common. Replaying all prefixes from scratch creates a quadratic denominator. No inference-time advantage, byte saving or wall-clock speedup follows from these fractions.

For publication compare cached state, periodic checkpoints, replay after edits or retractions and repeated queries per prefix at equal storage. Include ingestion, write amplification, checkpoint invalidation, serialized bytes, integer size, data access and p95 latency. A realistic float implementation should report discrepancies close to a tie. Otherwise classify the outcome solely as an exact cold-read result. The distinction between logical and actual v1 access in the [decision log](../DECISION_LOG.md) is material. Python iteration can fetch the next row before the sign check. Use v2 indexed reads for actual access counts.

## 4. Task success and generalization

The [generator](../benchmarks/generators/stream.py) exposes all candidate rule outputs and their complements. The actual rule is usually in the family by design. New episode IDs do not imply novel input patterns or new procedures. With a few binary features, repetitions are unavoidable. Hold out transformations and task families before claiming transfer. On [protocol 02](../results/processed/methods.csv), W32 slightly exceeds C on drift. D beats C under stable rules. B and E beat C on XOR. Recent majority beats C on MovieLens. These contrasts defeat any claim that reproducing C's action improves task quality generally. Report paired differences as descriptive.

MovieLens timestamp thinning discards ratings. Shared movies and collection artifacts may correlate users, which weakens the independent-user bootstrap interpretation. Movie features are provided exogenously. No unseen-user recommendation, retrieval, lifecycle cost or successful forgetting is demonstrated. A retraction test that recomputes both methods on a new log does not establish deletion from cached derivatives.

## 5. Evidence integrity and reader limitations

- I reran seed 10 in each [screen](../results/raw/screen.jsonl) condition and seed 5000 in each procedural [confirmation](../results/raw/confirm.jsonl) condition. Non-timing experimental fields matched. On the 1,327 confirmation rows I checked totals and weighted sums from read histograms, triangular full-read denominators and parity of binary disagreements with the accuracy differences. These checks passed. I did not independently rerun all seeds, the original MovieLens transformation, or the model. Per-cluster totals omit per-event decisions, so reproducing individual cases requires the generator or original data.
- [Protocol 03](../experiments/protocols/03_reader.md) changes the decoder. Any different normalized answer is evidence against universal transfer to that decoder. A one-token task with a tiny quantized reader cannot validate long-form reasoning. Constant predictions can hide a failure. Report per-condition answer distributions, invalids, per-seed paired changes and paired accuracy alongside agreement.
- I checked that the evolving [reader records](../results/raw/reader.jsonl) matched regenerated labels, suffix lengths, filter actions and prompt character counts in a partial snapshot. Do not infer completeness from that check. The initial [analysis](../src/evaluation/analyze.py) keyed conditions by seed and could silently overwrite duplicates. Require unique pairs, valid condition keys, matching labels, digest and seed range. Count partial episodes explicitly and show how many of 64 were never attempted. The [runner](../experiments/scripts/reader.py) checks time between episodes, so one can overrun the nominal limit. Report actual stopping behavior and treat completion as potentially related to episode cost. Prefix caching and model cold starts complicate latency. Distinguish characters, prompt-evaluation counts and model tokens.
- The ZIP may omit Git history. The experiment scripts request a Git revision and exclusively create fixed raw output names. Provide a way to run inside a clean copy without relying on an existing Git repository or deleting archived evidence. Preserve a source digest manifest and the original revision strings.

**Disposition.** The exact cold-read claim survives under the explicit assumptions. Minimality, architectural priority, general skill acquisition, and a competitive LLM advantage remain unsupported. Broader acceptance requires new experiments and a practical use case for replay. Documentation alone cannot answer those questions.
