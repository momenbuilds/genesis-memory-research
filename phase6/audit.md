# Phase 6 · Prior exposure and failure audit

**No LongMemEval S question qualifies as wholly untouched.** For a restricted claim of no previous recorded generated-answer evaluation, 300 indices remain after reserving the first 20 and excluding the 180 IDs in Phases 4–5. Of those 300, 283 have prior retrieval scores and 17 were enumerated as abstentions. All 300 share at least one history session ID with the 180 previously evaluated histories. Indices 261 and 373 also have answer-session IDs in those histories. ID overlap flags possible dependence. It does not establish identical text, a reader seeing that text or memorization. [Question inventory](audit/tables/inventory.csv)

## How exposure accumulated

- [P1](../benchmarks/public/PROTOCOL.md) recorded all 500 [cleaned S](../benchmarks/public/results/s_cleaned.jsonl) and [Oracle](../benchmarks/public/results/oracle.jsonl) IDs, scoring the same 470 answerable IDs. [P3](../benchmarks/distractors/PROTOCOL.md) reused those 470 in a label-informed distractor manipulation with [archived picks](../benchmarks/distractors/results/raw.jsonl). The restored-input rerun is documented in the [run log](../benchmarks/distractors/RUN_LOG.md). P2 was [LoCoMo](../benchmarks/public/locomo/PROTOCOL.md). These pilots evaluate retrieval, independently of later numbered project phases.
- The [initial handoff](../DEEPSEEK_HANDOFF.md) discusses external benchmark work. [Phase 2](../PHASE_2_HANDOFF.md) proposes public evaluation. No additional LongMemEval answer IDs were established from these handoffs or the local synthetic and replay outputs.
- [Phase 3](../PHASE_3_HANDOFF.md) includes a distinct controlled temporal task and [six recorded S retrieval checks](../results/raw/lmeval_recall.jsonl). [Recall](../experiments/scripts/lmeval_recall.py) and [baseline](../experiments/scripts/lmeval_baselines.py) target the first matching session. The scripts have configurable question counts. Their defaults do not prove actual exposure. Respect the full 0–19 exclusion from the later split.
- [Phase 4](../PHASE_4_HANDOFF.md) used [30 dev and 50 held-out](../results/statistics/lmeval_split.json) IDs. [Phase 5](../PHASE_5_HANDOFF.md) used [40 dev and 60 confirmation](../results/statistics/lmeval_split_p5.json). The four ID sets are mutually disjoint. “Fresh” in these files can only refer to prior QA use under the archived workflow. No logs can rule out unrecorded use or model pretraining.
- [LongMemEval-V2](https://github.com/xiaowu0162/LongMemEval-V2/tree/2cc8c540bdb87fe6761629b585e727e1c4704520) uses multimodal web-agent histories, downstream QA and query latency, with a [separate dataset](https://huggingface.co/datasets/xiaowu0162/longmemeval-v2/tree/f152293e235517d504809563c833d7190b8c713b). No V2 evaluations were established by this audit. The [Genesis v2 script](../experiments/scripts/genesis_v2.py) is unrelated to that benchmark. S findings cannot establish V2 competence, experiential learning or a V2 score.

## What went wrong

The [joined records](audit/tables/joined.csv) contain 1,580 unique split × question × system keys. All have exactly one associated historical judge label. The [diagnostic table](audit/tables/diagnosis.csv) includes successful and unsuccessful cases by system. These are counts of repeated evaluations on 180 questions, not independent trials. This audit reads the saved flags without reconstructing prompts.

| Category | Judge-negative rows | Interpretation |
|---|---:|---|
| abs | 13 | Abstention question. No evidence-coverage inference. |
| none | 73 | No labeled answer session logged in context. |
| incomplete | 40 | Some evidence, but a missing session is certain by the all-session flag or a session-count bound. |
| uncertain | 63 | At least one hit in multi-session cases, with completeness unresolved. Also the fallback for missing or inconsistent gold metadata. |
| turn_proxy | 17 | Every labeled session represented by a selected turn. No guarantee the supporting turn was selected. |
| complete | 77 | All annotated sessions represented in whole-session methods or full context. Candidate downstream failures. |

**Correcting the Phase 5 retrospective.** [Phase 4's runner](../experiments/scripts/lmeval_run.py) logs an intersection test. It cannot establish complete evidence for multiple gold sessions. Of five Phase 4 held-out hybrid_10 misses, one is an abstention and four have uncertain coverage. Calling all four reasoning failures overstates the evidence. Full context has seven complete-session failures plus two abstention misses. Those failures could involve extraction, aggregation, chronology, generation, reference ambiguity or the judge. There is no controlled causal separation.

[Phase 5's runner](../experiments/scripts/lmeval_p5.py) adds the all-session flag. On p5conf, all eight hybrid_10 misses include complete session coverage. Of three hybrid_10_cot misses, one has incomplete coverage and two have complete coverage. Of nine cert misses, two have incomplete and seven complete coverage. In contrast, seven of the eight turn_20 misses have only a turn-level proxy and one misses at least one session. Evidence granularity matters. An answer judged correct with missing sessions also cautions against treating label coverage as necessary.

P5conf hybrid_10 to hybrid_10_cot changed six failures to successes and one success to failure. Among seven discordant pairs the two-sided exact sign probability is 2 × (1 + 7) / 128 = .125 under independent exchangeable directions. This is a retrospective diagnostic. The models had different prompts and generation limits (256 versus 512). Equal session-coverage categories cannot establish identical reader inputs. [Judge code](../experiments/scripts/lmeval_eval.py) uses a substring check for “yes” and preserves a binary label. Raw judge wording is unavailable in these files. A failure label is insufficient to identify the source of an error.

## Offline reproduction

Run from genesis using the pinned public cleaned S JSON and a new output directory. No model requests, new retrieval scoring or text exports.

```sh
python3 -B phase6/audit/prior.py ../LongMemEval/data/longmemeval_s_cleaned.json "$(mktemp -d)/tables"
```

[Audit script](audit/prior.py) checks source digest, inventory, matching keys, split isolation and complete system grids. It joins the four sets of raw predictions and historical evaluations by ID and system, independently of file order.

| Split | Predictions | Judge labels |
|---|---|---|
| dev | [240](../results/raw/lmeval_dev.jsonl) | [240](../results/raw/lmeval_dev_eval.jsonl) |
| heldout | [500](../results/raw/lmeval_heldout.jsonl) | [500](../results/raw/lmeval_heldout_eval.jsonl) |
| p5dev | [480](../results/raw/lmeval_p5dev.jsonl) | [480](../results/raw/lmeval_p5dev_eval.jsonl) |
| p5conf | [360](../results/raw/lmeval_p5conf.jsonl) | [360](../results/raw/lmeval_p5conf_eval.jsonl) |
