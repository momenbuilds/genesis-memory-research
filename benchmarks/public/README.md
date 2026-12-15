# Two public retrieval experiments

The question is whether spreading a fixed amount of lexical evidence across dialogue sessions improves coverage. The tested rule ranks each session's best BM25 message before any session's second, then repeats by depth. It has no knowledge of which sessions provide answers. In both full-history conditions this hard rule lost coverage. Removing irrelevant sessions changed the direction on LongMemEval. **These are custom retrieval diagnostics.** The experiments did not generate answers or evaluate the proposed Genesis learner, commercial products or official benchmark accuracy.

| Condition | Unit and cap | BM25 | Diversified BM25 | Paired difference, percentage points |
|---|---|---:|---:|---:|
| [Cleaned LongMemEval S](results/s_cleaned.jsonl) | 470 eligible questions, 5 messages | 56.38% | 40.21% | −16.17 [−20.00, −12.34] |
| [LongMemEval Oracle](results/oracle.jsonl) | Same eligible question IDs, 5 messages | 62.13% | 65.53% | +3.40 descriptive |
| [LoCoMo](locomo/results/raw.jsonl) | 1,527 eligible questions averaged first within 10 conversations, 128 words | 39.84% | 31.43% | −8.42 [−10.47, −6.65] |

Coverage means every labeled supporting message appears in the selected set. Multiple valid pieces of evidence could be interchangeable, some labels may be incomplete, and a reader could fail with all evidence present. An unlabeled message can be useful. These are not official QA scores. The 95% intervals resample the stated units and do not capture systematic annotation bias.

**P1 failed its prespecified improvement criterion.** [Protocol](PROTOCOL.md), [statistics](results/metadata.json) and [full sweep](results/summary.csv). In S the rule won on 8 questions and lost on 84, exact two-sided discordance p ≈ 4.14 × 10⁻¹⁷. The effect was adverse even for the multi-session subset (10.74% vs 21.49%). The Oracle contrast uses overlapping questions, and removing distractors also changes document frequencies. Do not assign the reversal solely to one cause. A user-only restriction at five turns looked competitive in aggregate (55.96% vs 56.38%) and reduced mean word count (348 vs 794), yet single-session assistant coverage fell to 5.36% from 87.50%. Aggregate coverage alone can conceal a severe subgroup failure.

**P2 met its prespecified replication criterion.** [Protocol](locomo/PROTOCOL.md), [statistics](locomo/results/metadata.json) and [full sweep](locomo/results/summary.csv). All ten conversation contrasts favored BM25, giving two-sided sign-flip p = 0.001953125. Both methods averaged approximately 127.1 words. Ten conversations limit precision, and templates can induce correlation. A question-directed speaker restriction reached 42.24% descriptively. It is a different method from the P1 user-only rule. Of 1,986 questions, 446 adversarial and 13 missing or unresolved evidence cases were excluded.

These are sequential exploratory experiments. P2 was specified after P1, before scoring LoCoMo. Each has one primary contrast. Both p values remain below .05 after a conservative factor of two, conditional on the respective sampling assumptions. The other methods, categories and budgets are descriptive. There is no basis here for rejecting all forms of diversity, neural retrieval or context optimization. A useful next control is to vary the number of irrelevant sessions while holding lexical weights and underlying evidence fixed. See [benchmark audit](BENCHMARKS.md).

## Reproduce from the genesis directory

Python 3.11+ standard library, internet for source downloads, no API keys or inference calls. The source SHA-256 digests in each metadata file identify the scripts and protocols at execution. These pilots preceded project integration and used content hashes in place of project commit IDs. The scripts refuse existing output directories.

```sh
D=$(mktemp -d)
python3 -IB benchmarks/public/pilot.py "$D/data" "$D/p1"
python3 -IB benchmarks/public/locomo/replicate.py "$D/data" "$D/p2"
python3 -IB benchmarks/public/check.py "$D/p1"
python3 -IB benchmarks/public/locomo/check.py "$D/p2"
for file in s_cleaned.jsonl oracle.jsonl summary.csv
do
  cmp "benchmarks/public/results/$file" "$D/p1/$file" || exit 1
done
for file in raw.jsonl summary.csv
do
  cmp "benchmarks/public/locomo/results/$file" "$D/p2/$file" || exit 1
done
```

Offline checks on distributed records need only the two check commands without their final path arguments. JSONL contains indices and counts, no dialogue content. P1 indices flatten input sessions in file order starting at zero. P2 indices flatten conversation session arrays in JSON object order starting at zero. Both retain budgeted ranked picks and enough cost data to recompute summary metrics. CPU time in metadata includes local reading and ranking and excludes dataset downloads. P1 timing also excludes final statistical analysis. CPU timing is environment-specific. Floating point summaries may differ in their last digits across Python versions. No claims of equal indexing cost or model token usage.
