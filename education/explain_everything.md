# How to explain the experiment

## Level 1 · A beginner

Imagine several people each suggest a route. Yesterday a road closed. You keep their past advice and which routes worked. You can trust the people with good recent records more, yet allow for the next road closure. This is a **switching filter**.

Suppose your notebook is available but your running scores have disappeared. Do you need to read the whole book just to choose left or right? Start with the latest page. Consider every possible set of scores you might have had before that page. If all of them lead to left, stop. Otherwise read another page. That is the certificate. You might still turn the wrong way. You have learned what the complete notebook would have recommended.

A second analogy helps with duplicates. Four screenshots of one traffic alert carry much less evidence than four independent eyewitnesses. Treating the screenshots as separate reports can make you confident and wrong. The [copy test](../results/processed/copies.csv) illustrates the effect.

A third analogy explains context. Filling five seats with one person from each department sounds fair. If two crucial witnesses are in the same department, spreading the seats can make the job impossible. In [the retrieval tests](../benchmarks/public/README.md), each seat held one message or part of a word budget.

## Level 2 · A software engineer

Think of event sourcing. A projector updates an array of positive weights on every observation. Each candidate program has a binary output. The projector multiplies the weight of every correct program by nine, normalizes and moves one thirty-second of the total mass back toward uniform. If the array is current, use it. Reading old events in that situation would waste work.

With no valid cache, the reverse projector starts with one score per program, +1 if it votes yes and −1 otherwise. For each unread step it mixes scores using the known transition. If every score is nonnegative the result is yes. If every score is negative the result is no. Otherwise it reads one row and multiplies each score by the associated evidence. At the beginning it sums them because the original weights were equal. Follow [the implementation](../src/context/certificate.py) and run the [two-rule example](../mathematics/numerical_examples.py).

![Reverse projector](../results/figures/mechanism.png)

|If you remove this part|Consequence|
|---|---|
|Positive evidence contract|An unseen row could reverse signs or destroy all mass.|
|Reset|Old wins can dominate. With an identity transition a mixed-sign query stays mixed.|
|Reverse sign check|Exact replay remains possible at full cost.|
|Tie convention|Two readers can disagree exactly at equality.|
|The right programs|Fast inference can reproduce an ineffective model. See [triples](../results/processed/transfer.csv).|
|The slow prior|Reacquisition can suffer on returning rules. See [recurrence](../results/statistics/recurrence.json).|
|Complete-history baseline|There is no ground truth for a fidelity test.|
|Warm cache control|We might mistake avoidable baseline work for an end-to-end improvement.|

## Level 3 · Mathematical defense

The [symbol guide](glossary.md) and [equation source](../manuscript/equations.tex) go together.

**Likelihoods and posterior weights.** A likelihood compares how plausible an observation would be under each rule. When the assumed noise rate is 10%, a matching rule assigns the label probability 0.9 and a mismatching one 0.1. Their ratio is nine. Equal weights become 90% and 10%, then the reset takes the first to 88.75%. This is Bayes-style conditioning followed by prediction. Even a correct computation can use the wrong likelihood model. Protocol 02 deliberately uses a different noise rate. The [foundations](../mathematics/foundations.tex) state when the Bayesian interpretation holds.

**Transpose and sign.** Computing a weighted sum of final votes is a dot product. A transpose moves a linear operation from one side of that product to the other. Like working backwards from a test assertion, this lets us compute how each possible starting score would affect the final decision. Dividing all scores by a positive sum changes the scale, never the sign. With two experts the reverse example gives 35,092 and −3,348. Even multiplying the negative term by nine leaves 4,960. The basic sign check misses that shortcut.

**Worst-case bounds.** Think of an interval as a range of admissible input values. A positive score is minimized by multiplying by one, a negative by nine. The lower vector takes all those choices at once. This is exact when every coordinate can vary independently. If rules are complementary, some combinations are impossible. Removing those constraints makes the certificate conservative. [Protocol 05](../results/processed/bounds.csv) shows why computing this tighter certificate at every step was too expensive. See [proofs](../mathematics/proofs.tex).

**Information, compression and utility.** Compressing two equally likely answers to a constant removes one bit of uncertainty from storage and loses all ability to distinguish them. In contrast, a stored yes/no action can preserve a particular decision perfectly while losing its probability and rationale. That is a task-specific distortion criterion. We did not estimate mutual information, a rate-distortion curve or the [information bottleneck](https://arxiv.org/abs/physics/0004057). For a set of observations, utility is success on a fixed question. If a password requires two halves, either alone can have utility zero, while together they give one. The second half has greater marginal value after the first. That violates diminishing returns. [Enumerating masks](../experiments/scripts/edits.py) tests this without assuming a greedy guarantee.

**Learning.** Imagine an on-call rota. The latest person matters most, but someone who served before may return. A slow prior averages past successful distributions. With rate 1/128, slow mass 0.6 and current posterior 0.9, it moves to 0.60234375. [Code](../experiments/scripts/recurrence.py) uses the old slow state for the current reset. This is the [published Share-θ update](https://proceedings.neurips.cc/paper_files/paper/2021/file/3e9f7c16bd1cdea78f8e2eea72dfdfbe-Paper.pdf#page=7). It can penalize a genuinely new schedule. The exact reverse proof applies only to the fixed transition.

**Statistics.** A stream is like a test suite with shared fixtures. If the fixture fails, many tests move together. Draw whole suites with replacement and recompute both methods on the same draws. The middle 95% of the resulting differences form a bootstrap interval. It describes sampling sensitivity under the independence assumptions. It cannot fix biased tasks. A change from 54% to 71% is 17 percentage points. Predicting probability 0.8 when the label is one incurs squared error 0.04. This Brier score captures more than calibration. See the [estimators](../mathematics/learning.tex) and [analysis code](../src/evaluation/analyze.py).
