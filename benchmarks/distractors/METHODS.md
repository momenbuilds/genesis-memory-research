# Why a fixed-weight control matters

A [LongMemEval](https://github.com/xiaowu0162/LongMemEval) history contains sessions with individual messages marked as evidence. We use [cleaned S](https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned/tree/98d7416c24c778c2fee6e6f3006e7a073259d48f) only. A cap of five messages controls count. It does not control context tokens. Supporting messages may be redundant and need not suffice for an answer. The experiment deliberately conditions on labels to construct increasingly difficult search spaces. A deployed method cannot select this starting set without additional information.

Given a fixed history and query, score each message as in [P1](../public/PROTOCOL.md). Consider two ways to increase the number of candidate sessions. In one, restrict one fixed global ranking. In the other, recompute term rarity and average length on just the remaining messages. Both keep the query and original messages unchanged. The first addresses competition between candidates, while the second also captures scoring shifts. These are different counterfactuals on a fixed known corpus. Neither automatically predicts true long-term agent behavior.

## A deterministic check

Fix the BM25 weights, message contents, and total order for breaking ties. Adding complete new sessions never changes the relative BM25 order of old messages. For every old message its within-session rank also remains unchanged. Sorting first by within-session rank and then by BM25 therefore preserves relative order among old messages. So does dividing a score by its one-based within-session rank and breaking ties by original lexical order. In all three cases a previously excluded positive cannot re-enter the first five when more whole sessions are added. The set of retained positive messages can only shrink. This is a property of these ranking rules, with no novelty claim. It does **not** imply that the gap between two rules is monotone. The guard's adaptive swap and recomputed BM25 weights lie outside this argument.

Example with a two-message cap. Two sessions provide one gold message each. Lexical scores for the first session are 10 (gold) and 9 (extra). The second session scores 8 (gold) and 7 (extra). The hard rule retrieves 10 and 8, while lexical retrieval chooses 10 and 9. A new session scoring 9.5 displaces 8 from the hard list. In a different question where 10 and 9 are both gold in one session, adding a session scoring only 1 defeats the hard rule while plain retrieval still succeeds. Which pattern dominates is empirical.

## Reproduction and audit

From the repository root with Python 3.11+ and standard library, use a fresh data cache outside the project. The first call downloads the public file and checks its hash. All writes require a fresh results path.

```sh
D=$(mktemp -d)
python3 -IB benchmarks/distractors/study.py "$D/data" "$D/results"
python3 -IB benchmarks/distractors/check.py "$D/results"
python3 -IB benchmarks/distractors/rank_check.py "$D/data" "$D/results"
for f in raw.jsonl summary.csv contrasts.json
do
  cmp "benchmarks/distractors/results/$f" "$D/results/$f" || exit 1
done
```

For offline verification run `python3 -IB benchmarks/distractors/check.py`. It re-derives all CSV outcomes, checks the monotonicity property, guard constraints, method agreement with P1 on the full histories and nested eligibility. The separate rank audit re-runs P1's own sorting on the first eight included questions and their first eight dose cells (one permutation per question). This sample catches implementation mismatches without redownloading the file when the cache is present. It does not independently validate the underlying labels or judge answers. Last-bit numeric differences across Python versions are possible.

[Raw schema](results/raw.jsonl) has one line per eligible question. Each stores original session message counts, zero-based gold IDs, a sparse map of picked IDs to word counts and 50 cells. IDs refer to the original flattened S history. Each cell stores repetition, requested dose, actual additions k, candidate count n and each arm. Each arm contains four lists of chosen IDs in the order plain, hard, guard, discount, then either null or the candidate replacement ID, replacement score and fifth score as a triple. Endpoint cells have repetition zero and are counted once per question. Labels and selected message identifiers are evaluation metadata. No dialogue text, embeddings or model outputs are included.

[Run log and recovery](RUN_LOG.md) records a cache interruption, rerun and verification. Regenerate the editable SVG from the repository root with `python3 -IB benchmarks/distractors/figure.py /tmp/p3.svg`. The original failed offline checker is archived only to preserve the history of its ordering bug.
