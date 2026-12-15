# Algorithms and interfaces

An observation has a time index, one vote per procedure and a delayed observed bit. A separate clean bit belongs to the scorer. Only the generator and evaluator know the active rule. The external reader never parses unstructured text. All integrations are offline research code.

~~~text
A  For each rule multiply score by .9 and add +1 for a match, −1 otherwise.
   Choose the current leader's vote before seeing the next label.
B  Increment pattern and global label histograms. Predict exact majority,
   backing off to global majority if the pattern is unseen.
C  Weight rules by 9 on a match and 1 otherwise. Normalize. Mix 1/32
   uniform mass. Predict the bit carrying at least half the next mass.
D  Increment signed scores without decay. Apply best cumulative rule.
E  Order old votes by Hamming distance and recency. Vote over first eight labels.
F  Start with query signs. Work backwards. Project by the transpose.
   All nonnegative gives 1. All negative gives 0. Otherwise fetch one row,
   multiply and repeat. At exhaustion return whether the sum is nonnegative.
~~~

A, B, D and E are [screen controls](../src/learning/alternatives.py). Ties choose the first leader or predict one for a tied majority. In B, repeated patterns share an address, while E has retrieval cost proportional to history at constant cap. A and D use full feedback to score every candidate, which is infeasible if alternative outcomes are missing. A is a recency heuristic, without a learned counterfactual evaluator. Only C and F have a shared correctness contract. See [arithmetic](../mathematics/derivations.tex) and [complexity](../mathematics/complexity_analysis.md).

## Context construction

[The compiler](../src/context/certificate.py) receives votes as a task specification, identifies the contrast, verifies sufficiency, expands one observation at a time and returns an action plus expansion length. It needs a positive likelihood row for every inspected step. Skipped records are neither permanently forgotten nor removed from storage. In a separate [reader probe](../experiments/scripts/reader.py) the same length selects the latest chronological examples. There is no action hint in that prompt. The proof does not apply when an LM consumes it.

The [bounded variant](../src/context/bounded.py) propagates adversarial endpoints at each step. The [batch variant](../src/compression/majority.py) guesses the top rule from 16 records and tests its worst opposing vote. If that fails it reuses answers only for identical votes on this snapshot. The [edit benchmark](../experiments/scripts/edits.py) reconstructs a prefix before an edit from the last valid checkpoint and applies the repaired suffix. A production system would have to invalidate dependent caches atomically.

## Procedure learning

[Transfer](../experiments/scripts/transfer.py) constructs all single-bit programs and optionally all pairs, with both output polarities. Across ten inputs the counts are 20 and 110, with 45 unordered pairs. For example input 101 gives XOR of the first and last bits equal to zero. Inversion yields one. C updates normalized vote weights, D16 uses net correctness on a rolling 16, and raw nearest-neighbor search compares 10-bit input patterns. Program enumeration happens by design. No invented skill is credited to the learner.

[Recurrence](../experiments/scripts/recurrence.py) adds a slowly moving distribution over successful programs. See [equations](../mathematics/learning.tex). Model memory grows from one to two weight vectors. This update depends on previous normalized states, so applying F to it is unsupported.
