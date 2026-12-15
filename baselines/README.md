# Baseline index

- [Screen and confirmation](../experiments/scripts/confirm.py) implement empty, last, recent majority, compressed counts, cumulative and discounted program leaders, Hamming nearest-neighbor vote, fixed-share filtering and fixed suffix replay.
- [Timing](../experiments/scripts/cost.py) contrasts float and exact, cached and uncached. [Edits](../experiments/scripts/edits.py) includes periodic checkpoints, stale cache and lazy rebuild. [Batch](../experiments/scripts/batch.py) includes shared rows and memoization.
- [Transfer](../experiments/scripts/transfer.py) and [recurrence](../experiments/scripts/recurrence.py) add larger program families, rolling empirical best and a mixing-past-posteriors method. [LM](../experiments/scripts/reader.py) compares full, empty, fixed count, adaptive count and matched random.
- [Public probes](../benchmarks/public/README.md) include BM25, recency, role restriction and diversification. [Sensitivity](../benchmarks/distractors/README.md) holds lexical weights fixed.

The full-history prompt and numeric replay use different consumers. Do not pool their costs. No dense embedding, production file agent, graph, neural memory training, hosted competitor, model-generated rolling summary, LLMLingua or official QA reader was executed. [Comparisons](../competitors/comparison_matrix.csv) are evidence reviews only.
