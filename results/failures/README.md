# Rejected conclusions

|Claim rejected|Evidence|
|---|---|
|Universal task advantage|[Confirmation](../raw/confirm.jsonl). A short majority wins on MovieLens, cumulative scores on stable streams and exact counts on XOR.|
|Uniformly short replay|[Timing](../raw/cost.jsonl). Neutral observations force complete scans.|
|Copies are independent|[Injection](../raw/copies.jsonl). Ideal deduplication simply receives each original once.|
|Basic scan is shortest or tighter bound is practical|[Review](../../reviews/adversarial_review.md) gives a counterexample. [Bounds](../raw/bounds.jsonl) miss both thresholds at odds 9. Only per-trial medians of the three timing repeats survive.|
|Universal edit and batch savings|[Edits](../raw/edits.jsonl) and [batch](../raw/batch.jsonl) show checkpoint and memoization advantages. The lazy limit is checked between queries.|
|General skill acquisition|[Transfer](../raw/transfer.jsonl). Adding programs does little on triples. [Slow resets](../raw/recurrence.jsonl) help familiar switches but show no supported benefit on fresh ones.|
|Always diversify|[P1 and P2](../../benchmarks/public/README.md), [P3](../../benchmarks/distractors/README.md). Results depend on annotations and session availability.|

The initial model download timed out. A resumed transfer matched the upstream SHA-256. An optional combined package install failed with a PyMuPDF metadata mismatch. Matplotlib installed separately and local inference used Ollama. The [P3 cache interruption](../../benchmarks/distractors/RUN_LOG.md) and initial checker are retained with the verified rerun. Development F v1 could fetch one extra record. Protocol 02 uses indexed v2 for actual accesses.
