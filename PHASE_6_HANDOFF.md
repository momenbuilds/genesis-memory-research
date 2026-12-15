# Phase 6 | Can message groups replace long session prompts?

**Decision — reject the proposed interaction bonuses.** A simple turn-level reader is the better efficiency candidate for a larger study. Phase 6 is a preliminary experimental contribution. There is no demonstrated breakthrough or superiority over commercial memory systems.

## THE STRONGEST DEFENSIBLE SCIENTIFIC CONTRIBUTION

On 48 LongMemEval-S questions without prior recorded answer generation, selecting twenty individual turns matched the observed hybrid ten-session answer count with 87.2% fewer mean reader input tokens. Adding explicitly optimized local pair and triple interactions to a hierarchical turn selector produced zero net correct answers over its matched ablation and increased mean reader input by 36.8%. On the 24 multi-session questions those interactions lowered complete marked-turn inclusion from 18 to 15 while leaving the correct count at 17. This falsifies the practical case for these particular adjacency bonuses on this sample. It leaves genuine cross-session complementarity open. Separately, the proof audit corrects an earlier exponential-cost claim for independent evidence intervals. Neither result establishes mathematical priority or accuracy equivalence.

## Evidence and design

[Start with the chart](phase6/tradeoff.svg) · [per-question evidence](phase6/test.jsonl) · [all strata](phase6/summary.csv) · [paired statistics](phase6/paired.json) · [failure categories](phase6/diagnosis.csv) · [reproduce](phase6/rerun.md)

![Performance and reader input](phase6/tradeoff.png)

The [exposure audit](phase6/audit.md) matched 1,580 previous judgments to 180 questions. Excluding those plus the first twenty left 300 candidates. Earlier lexical studies had already scored the 470 answerable questions, and all candidates share history identifiers with previously evaluated histories. There is no wholly fresh S split. The [predefined sample](phase6/split.json) uses 24 multi-session questions and 24 others, including 12 single-session questions. It is not prevalence-weighted. Phase 5's 57/60 used a different distribution. No matched comparison here supports a drop from 95%, recovery of 95% or a 96–98% estimate.

All nine arms use the [Phase 5 template](experiments/scripts/lmeval_p5.py) corresponding to the [official CoT prompt](https://github.com/xiaowu0162/LongMemEval/blob/9e0b455f4ef0e2ab8f2e582289761153549043fc/src/generation/run_generation.py), temperature zero, 512 completion tokens and the same DeepSeek V4.1 Flash binary judge. The model, output cap and rendering differ from the official benchmark setup. These are independent judgments. Thirty-eight reader outputs hit the cap. An answer can still be judged correct after truncation. The experiment neither trains a reranker nor labels natural-language truth.

|System|Correct /48|Multi /24|Single /12|Mean input|Mean output|Free /32|Paid /16|
|---|---:|---:|---:|---:|---:|---:|---:|
|Hybrid 5|37|17|11|14,179|273|22|15|
|Hybrid 10, primary|40|18|11|27,173|271|26|14|
|Hybrid 20|41|20|12|52,763|275|27|14|
|Turn 20|40|18|11|3,475|255|24|16|
|Hierarchical 20|38|17|10|3,524|254|22|16|
|Aggregate|41|19|11|4,657|274|27|14|
|Adaptive k|31|11|11|6,304|244|19|12|
|Genesis v4|39|17|11|3,571|259|24|15|
|Unary ablation|39|17|11|2,610|280|25|14|

All use hybrid BM25 and text-embedding-3-small. Hierarchical selects within the ten leading sessions. Aggregate pools all their user turns with ten top local turns. Adaptive k uses the [published largest-gap rule](https://aclanthology.org/2025.emnlp-main.1017.pdf) within the first twenty session scores. Turn renderers clip each message at 1,500 characters. An index hit can hide loss of the answer span. Indexing cost is shared here. A native session-only system could omit turn embeddings. Turn 20 used 86.4% fewer combined reader tokens than hybrid 10. Neither reader-token ratio establishes lower total deployment cost.

### Uncertainty and interpretation

The [frozen criteria](phase6/freeze.md) require an accuracy advantage or a lower difference bound above −5 percentage points with at least 50% input savings, plus evidence beyond the ablation. Genesis lost four and won three against hybrid 10, a difference of −2.1 points with a paired question bootstrap 95% interval of [−12.5, +8.3]. Against unary it won once and lost once, interval [−6.25, +6.25]. Both two-sided exact sign p values remained 1 after Bonferroni correction. Turn 20 traded four wins for four losses versus hybrid 10, interval [−12.5, +12.5]. The aggregate control's one extra correct answer is descriptive.

Five thousand paired draws resample questions, allowing the category mix to fluctuate. Shared-answer components are all singletons. Shared-history grouping yields 11 components including one of 37, with an unstable v4 versus hybrid 10 interval [−18.2,+18.2]. The zero-width grouped ablation interval reflects cancellation in one component. Excluding index 373, whose answer ID overlaps an earlier history, leaves the main difference at −1/47. Nominal Wilson bars in the figure assume independence. Question selection, prompt truncation, common judge and shared histories constrain inference.

### Failures and candidate selection

The [oracle pilot](phase6/dev_notes.md) gave 9/9 on answerable questions for both evidence views. Two empty-context abstention failures explain their aggregate difference. The [design](phase6/design.md) was frozen after the feasibility test, without retuning after evaluation. The [deployed selector](phase6/v4.py) uses turn ranks, speaker and same-session contiguous pairs and triples. It optimizes its proxy exactly under exact arithmetic. It spends all available turn slots and has no cross-session dependency factor or factual certificate. [Derivations](mathematics/phase6.tex) prove the recurrence and show that pairs alone cannot represent every conjunction. The [independent review](reviews/phase6_experimental.md) includes a case where the bonus crowds out a necessary second session.

On test, eight of nine v4 failures lacked at least one labeled session. One failed with all marked indices present. Hybrid 10 had three missing-session and five all-marked failures. Hybrid 20 included every marked turn yet missed five answerable questions and both abstentions. Thus perfect annotated retrieval did not guarantee success. Even these observations cannot uniquely separate decomposition, distractors, aggregation, date reasoning, annotation quality, length limits and judging mistakes. See [diagnostic counts](phase6/diagnosis.csv) and [temporal, update and abstention strata](phase6/summary.csv).

### Closed-world alternative

[Engine](phase6/engine.py) · [200 generated records](phase6/closed.jsonl) · [free-form probe](phase6/operation.jsonl) · [label-only control](phase6/short.jsonl) · [intervals](phase6/probe_summary.json)

A second design executes revisions, duplicate handling, provenance, summation and threshold checks over an explicitly exhaustive event schema. The engine agreed with exhaustive possible-world enumeration on all 200 generated cases, resolving 157 and withholding judgment on 43. Raw addition gave 102 unsafe assertions, last arrival 57 and latest revision with arbitrary tie breaking 43. Unsafe counts include categorical answers when both outcomes are possible. Latest revision got all resolved cases right. The benefit there is knowing when to abstain.

On 40 additional logs supplied directly as records, the free reader returned 21 correct formatted labels and hit the 512-token cap on every other case. No completed wrong label occurred. On 40 new cases the paid short-answer control always said UNKNOWN, correct on 12. Prompt, route and examples differ. The latter is a failure of this control. A hard-coded interpreter receives the intended program by construction. No natural-language parser, general arithmetic advantage or LongMemEval integration is established.

### Earlier mathematics and literature

[Independent audit](reviews/phase6_math.md) · [proofs](mathematics/phase6_audit.tex) · [counterexamples](reviews/phase6_math.json) · [literature](literature/phase6.md) · [novelty](phase6/novelty.md)

For independent diagonal boxes and fixed nonnegative transitions, jointly attainable endpoints propagate backwards in one pass, O(tK) for fixed share. The check matched 1,984 exhaustive cases. This corrects an earlier hardness assertion and follows established inference ideas. Coupled edits, adaptive evidence-dependent transitions, zero mass and floating-point rounding require separate treatment. The audit also corrects the matrix product and distinguishes temporary edits from persistent tree updates. Historical code and claims remain unchanged for traceability.

All five requested PDF files were obtained and selectively reviewed. One was withdrawn. The review is incomplete. TallyMem and ExecutionRAG preclude generic executable-memory priority. The secondary [V2 review](phase6/audit.md) found no prior V2 execution. No V2 or new experiential-learning score is claimed. No dense graph training, cross-corpus QA replication or competitive product run was performed.

### Budget, recovery and next decision

[Starting ledger](phase6/ledger_start.json) · [ending ledger](phase6/ledger_end.json) · [route amendment](phase6/recovery.md) · [beginner explanation](education/phase6.md)

The project ledger increased from $0.886110 to $1.532592, an estimated Phase 6 increment of $0.646482 including shared embeddings, reader calls, diagnostics, interrupted grids and judging. Remaining headroom is approximately $3.47. This is local accounting, not a provider invoice. After the daily free quota, 32 complete questions stayed on the free route and all nine arms on each of the remaining 16 ran on the paid route of the same advertised revision. Route assignment followed completion order and is confounded with question type. Every within-question comparison uses one route. Partial files are preserved and excluded from primary analysis. No credentials, provider caches or original dataset are packaged.

**Supported** — measured differences on this sample, exact optimization of a narrow proxy, and a conditional completeness result for a finite schema. **Unsupported** — a new general memory mechanism, parity at 95%, reliable natural-language completeness, lower total system cost, novel mathematical priority, real-world skill learning or superiority over Supermemory. For further work prioritize a new corpus and equal-budget comparisons of event identity and cross-session dependencies against turn and aggregate controls.
