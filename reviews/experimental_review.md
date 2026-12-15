# Second independent review · protocols 07–09

**Verdict.** Reject a claim of novel continual intelligence or a universal speedup. Accept these as preliminary tests of a sufficient condition and of established tracking algorithms under particular data-generating assumptions. The analyses answer different questions. Combining their best numbers into a single system result would mislead readers.

## 07 · The batch shortcut fails its adoption criterion

[Protocol](../experiments/protocols/07_batch.md) · [code](../src/compression/majority.py) · [raw](../results/raw/batch.jsonl) · [table](../results/processed/batch.csv)

If one expert has strictly more than half the total weight, its vote alone gives the strict majority on any binary query. The reverse scan certifies this stronger condition using signed weights +1 for the proposed expert and −1 for all others. A bad guess incurs work and triggers fallback. I checked all 256 snapshot keys, each with all 15 combinations of batch size and method, no recorded decision mismatch and distinct-row counts bounded by requests. The [unit test](../tests/test_majority.py) also covers all two-expert histories through length four. These are fidelity checks against a frozen state. Later simulated examples supply query vectors only. No adaptation, truth accuracy or held-out task completion is being measured here.

At 128 questions, only the four-bit 10% noise setting clears the required 20% median speedup over both truncated controls. At four bits and 30% noise the shortcut took about 961 µs versus 840 µs for memoization. At sixteen bits and 10% noise it took about 23,698 µs versus 23,327 µs for individual certificates. At sixteen bits and 30% noise the improvement over individual certificates was under 1%. The universal-use criterion fails. In every 128-question condition the shortcut also increased mean distinct rows over memoization.

The [timer](../experiments/scripts/batch.py) includes probability calculation for full and warm methods. It leaves uncaptured how cheaply a warm baseline could memoize decisions, store a certified majority index or skip probability calculation. The comparison against the two truncated controls is more relevant for the specified criterion. Each timing is a single invocation per seed, sensitive to machine load. The calls field on cached methods counts index requests including hits. It cannot be interpreted as arithmetic operations, disk reads, latency or energy. Count cache accesses separately from underlying row loads.

## 08 · Generalization is restricted to new inputs in a supplied library

[Protocol](../experiments/protocols/08_transfer.md) · [generator and policies](../experiments/scripts/transfer.py) · [raw](../results/raw/transfer.jsonl) · [statistics](../results/statistics/transfer.json) · [phase table](../results/processed/transfer.csv)

The implementation draws 256 distinct inputs per stream and scores each action before incorporating its noisy label. The rules repeat in order A,B,A,C. I checked the sampled masks, repeated rule and phase-count ranges. C20 uses the first 20 entries of the vote vector through Python zip truncation. This works because singles precede pairs, an invariant worth testing explicitly. The paired seed bootstrap uses 96 stream differences. Reusing seeds across families prevents treating all three conditions as independent replicates.

On two-bit parity, C110 beats C20 by 40.57 percentage points, paired interval [39.82, 41.31]. This clears the threshold for adding explicitly supplied pair rules. The effect includes a change in hypothesis class and dilution of prior mass over singles. Weight count rises by a factor of 5.5. Every trial computes the full 110-vote vector for all methods together. The timing cannot identify the per-method price. On single-bit targets C110 loses 2.50 points. On unseen three-bit rules both are near chance. This is evidence for within-family prediction on distinct inputs, with no autonomous discovery of a new rule representation. Compare also the same-library discounted best expert at 87.54% versus 90.37% for C110 on pairs. Do not report a 40-point advantage over the strongest tested policy.

The earlier return to A is informative. On pair targets C110 scores 52.86% in the initial eight tasks of block 3, compared with 78.91% for the cumulative best program. This motivates a different forgetting policy but does not isolate forgetting from switch dynamics. A matched novel-rule counterfactual helps address this in 09.

## 09 · The published update is correctly attributed

[Protocol](../experiments/protocols/09_recurrence.md) · [implementation](../experiments/scripts/recurrence.py) · [raw](../results/raw/recurrence.jsonl) · [statistics](../results/statistics/recurrence.json)

James Robinson and Mark Herbster, [Improved Regret Bounds for Tracking Experts with Memory, NeurIPS 2021](https://proceedings.neurips.cc/paper_files/paper/2021/hash/3e9f7c16bd1cdea78f8e2eea72dfdfbe-Abstract.html), §3.1 and [Algorithm 2, lines 7–9, equations 16–17](https://proceedings.neurips.cc/paper_files/paper/2021/file/3e9f7c16bd1cdea78f8e2eea72dfdfbe-Paper.pdf#page=7), supply the Share-θ update. For zero-one expert loss on the observed label and learning rate ln(9), exponentiated weights give a match-to-mismatch ratio of nine. Normalizing yields the code's posterior. The next prediction weights mix that posterior with the **previous** slow vector, then the slow vector incorporates the posterior. Both vectors start uniform. The order and coefficients agree. The half-uniform interpolation is a separate control. No claim to the authors' regret bound is warranted here. Their parameter prescription and loss assumptions do not follow from evaluating thresholded predictions against clean latent labels.

The 128 paired schedules share inputs, noise and candidate masks within each seed. I checked matching five-mask lists, distinct masks and early score ranges. ABABA contributes 510 additional correct Share-θ decisions out of 3,072 early opportunities relative to fixed share. This is +16.60 points [15.23, 18.00] on the first eight decisions after each of three returns, above the planned threshold. Over all 320 steps the gap shrinks to +3.16 points. ABCDE instead yields 20 fewer early successes, −0.65 points [−1.66, 0.36]. The latter interval includes zero, so avoid claiming reliable early harm. The all-step difference on ABCDE is descriptively negative. These intervals resample trajectories, not individual decisions. Do not infer a tested interaction from two separate intervals.

ABABA repeats exactly the same two rules at fixed switch intervals. ABCDE introduces three new rules. Their contrast changes recurrence, diversity and exposure together. A stronger study would hold rule diversity fixed, vary how long each rule has been absent and test uncertain change times. Compare a cumulative expert baseline on these same schedules before elevating Share-θ to the best available method. The longer-lived vector uses additional state. No experiment here validates a combination of this floating-point learner with the exact integer replay certificate.

## Release checks

The [reproduction harness](../reproduce.py) stages a fresh tree and creates a local Git snapshot, addressing the original raw-path collision and lack of release Git history. Git remains a runtime dependency. [Deterministic comparison](../src/verification/compare.py) removes clocks and environment fields, leaving timing claims outside its scope. [Reader analysis](../src/evaluation/analyze.py) now checks duplicate conditions, seed continuity, model digest and consistent labels within seed. Partial-call records still need an explicit stopping account. Audit of retained summaries and a new simulation run are distinct tasks. Some byte comparisons can be Python-version sensitive.

I independently called the harness staging function in a temporary directory and ran its unit-test command. Seven tests passed. I reran the three complete experiment modules in the staged directory and compared the generated JSONL against the release with the verification module. The 256 batch, 288 transfer and 256 recurrence rows matched the [recorded deterministic digests](../results/statistics/replay_check.txt). This verifies same-environment reproducibility of those fields. I did not rerun the model or time the entire package installation.

```sh
python3 -B - <<'PY'
import pathlib, subprocess, sys, tempfile
import reproduce
from src.verification.compare import compare
with tempfile.TemporaryDirectory() as directory:
    target = pathlib.Path(directory)
    reproduce.stage(target)
    subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"],
                   cwd=target, check=True)
    for study in ("recurrence", "transfer", "batch"):
        subprocess.run([sys.executable, "-B", "-m", "experiments.scripts." + study],
                       cwd=target, check=True)
        compare(target, [study])
PY
```
