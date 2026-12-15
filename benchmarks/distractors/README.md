# P3 · One added session reverses the average advantage of hard diversity

On these 470 [previously analyzed questions](../public/README.md), **competition for places alone was sufficient to reverse the average difference**. The intervention adds whole sessions without marked answers while freezing every lexical score. With a cap of five messages, round-robin beats plain BM25 by 1.70 percentage points when only sessions containing evidence are available. One extra session chosen in eight deterministic permutations per question reverses that mean contrast to −5.03 points. This describes the aggregate, not a reversal on each question.

![Difference in complete coverage versus BM25 as sessions are added](results/doses.svg)

| Extra sessions | Plain coverage, fixed | Hard coverage, fixed | Hard minus plain, fixed | Hard minus plain, recomputed |
|---|---:|---:|---:|---:|
| 0 | 67.87% | 69.57% | +1.70 pp | +3.40 pp |
| 1 | 66.86% | 61.84% | −5.03 pp | −2.13 pp |
| 2 | 66.09% | 54.87% | −11.22 pp | −10.32 pp |
| 4 | 65.21% | 42.77% | −22.45 pp | −21.49 pp |
| 8 | 63.43% | 42.58% | −20.85 pp | −20.61 pp |
| 16 | 61.22% | 42.45% | −18.78 pp | −18.75 pp |
| 32 | 58.32% | 41.41% | −16.91 pp | −17.18 pp |
| All (mean 45.90) | 56.38% | 40.21% | −16.17 pp | −16.17 pp |

[Raw picks](results/raw.jsonl) · [Metrics for all 64 cells](results/summary.csv) · [Endpoint contrasts](results/contrasts.json). Complete means retrieving every annotated positive message. The endpoint change with fixed weights is −17.87 pp, with paired question bootstrap interval [−21.49, −14.26]. Refitting IDF and mean length gives −19.57 pp [−23.40, −15.74]. The difference in changes is +1.70 pp [−0.21, +3.62], offering little basis to assert an independent effect of refitting. All intervals are descriptive 95% intervals.

**Why the largest gap is at four.** At four additions, every question has at least five sessions. Hard diversity then spends the entire cap on distinct sessions and cannot retrieve two marked turns from one session. At higher doses, hard coverage decays more slowly than plain coverage, narrowing the gap even though both decline. This is a mechanism that can explain the pattern. The largest gap is a descriptive observation among tested doses.

**Softer controls.** At full history the continuous penalty covers 46.60% (−9.79 pp). Replacing only a repeated fifth result when an unseen session scores within 5% of it changes 57 of 470 selections, winning once and losing once for a net zero coverage change. Across the eight equally weighted doses its mean and worst gaps are −0.10 and −0.35 pp with frozen weights, −0.05 and −0.24 pp with refits. The guard mainly stays close to the baseline. There is no evidence to favor it over plain BM25 here.

**Cost.** At full history all methods consider 492.78 messages on average. Mean selected word counts are 794.50 plain, 789.41 hard, 771.51 continuous and 793.49 guarded. Indexing, query execution and ranking computations are shared in this experiment. The [runtime record](results/metadata.json) is for the combined study. A five-message budget neither equalizes words nor measures model tokens.

**Scope.** [Protocol](PROTOCOL.md) and [implementation and audit instructions](METHODS.md). P3 is a constructed sensitivity analysis on seen data. The zero condition uses S support annotations, distinct from the released Oracle history. Full S statistics in the frozen arm are an experimental control. Unmarked turns can help a reader. No language model, task accuracy, causal effect on agents, retraining, production latency or vendor comparison is tested. The outcome does not exclude alternative diversity policies.
