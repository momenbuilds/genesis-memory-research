# Phase 18 final comparison protocol (precommitted before final paid runs)

## Source and selection

- Dataset: LoCoMo `locomo10.json`, SHA-256
  `79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4`.
- Selected subset: first 20 questions (original indices 0..19) of every one of
  the ten conversations = **200 questions**. File `phase18/data/locomo_all20.json`,
  SHA-256 `5e9f58a18dc349a390b80b7fb46bc0b9863f4598648d58b338449d08cc9fdde7`.
  Selection is fixed before any final run and is identical for both systems.
- Composition: multi-hop 79, temporal 86, open-domain 31, single-hop 4,
  adversarial 0 (second 20-question slice; first-20 original order).
  List/count subset uses the Phase-17 question-only rule
  (`phase17/v12_eval.py::is_list`): 28 questions. No post-hoc subset selection.

## Systems (frozen before final run)

- **Genesis candidate**: selected on the disjoint development conversation
  conv-41 (60 precommitted questions) only. Current validated default v7 =
  dense-only turn retrieval (`text-embedding-3-small`), compact
  `[date] speaker: text` rendering, MemoryBench LoCoMo reader/judge.
  The Phase-18 arm-C fact-index provider (`genesis_facts`, DeepSeek V4.1
  Flash D1 extractor, facts first over gate 0.30, coverage raw fallback) is
  evaluated on conv-41 dev60 before the freeze. Arm-C replaces v7 only if it
  shows a material dev gain without a large context/cost penalty.
- **Supermemory**: actual self-hosted `supermemory-server` v0.0.9 local
  binary over existing `.genesis-cache/sm-data`, local
  `bge-base-en-v1.5` embeddings, one namespace per conversation
  (`locomo0..9` = conv-26/30/41/42/43/44/47/48/49/50), one document per
  session (source format identical to Phase 7), queried read-only through
  `/ns/{ns}/search` with the same `searchLimit=30`, rendered by its own
  formatter (`supermemory/prompts.ts`). No document is re-ingested when its
  canonical content already matches.

## Matched harness

- Reader `deepseek-v4.1-flash-1214-uncensored`, judge
  `deepseek-v4.1-flash`, temperature 0, same LoCoMo answer/judge prompts,
  same 30 results, same 200 questions, same MemoryBench harness.
- Accounting: every paid call via the accounting proxy into the same ledger;
  hard guard at ledger 19.44 (reconciled + $0.1298 historical adjustment,
  absolute cap 19.6995). Ledger snapshot before/after each run identifies
  reader/judge/embedding costs by model.

## Outcomes

Primary: overall accuracy across 200 questions, paired by question
(win/loss/ties, exact sign-flip p, 10,000-draw conversation-cluster bootstrap
95% CI, seed 31415). Secondary: multi-hop, temporal, open-domain, single-hop,
list/count; mean context tokens; mean search/answer/total latency; costs.

## Amendment (2026-12-17 16:25 local, before final 200-question runs)

The unversioned judge alias `deepseek-v4.1-flash` began returning HTTP 400
"requires your own provider API key" (BYOK) from the provider after the
arm-C dev reader calls completed; the versioned model
`deepseek-v4.1-flash-1017` (same published price table: $0.30/$1.20 per 1M
tokens; the model named in the project environment) and all other versioned
aliases still work. Both final systems therefore use the same pinned judge
`deepseek-v4.1-flash-1017`, and the arm-C dev60 evaluation is re-judged with
the same pinned judge. Reader (`deepseek-v4.1-flash-1214-uncensored`),
questions, prompts, retrieval limit and accounting are unchanged. The already
completed 200-question runs of neither system existed at this time.

## Freeze decision (2026-12-17, before final runs)

Arm-C (`genesis_facts`) on conv-41 dev60: **35/60 = 58.3%** (multi-hop
11/15, temporal 3/15, open-domain 4/8, single-hop 14/15, adversarial 3/7;
avg context 705 tokens), versus the validated v7 development reference
44/60 = 73.3% (avg context 1,635 tokens). The arm-C result is below v7 on the
same questions (judge amended to `deepseek-v4.1-flash-1017`; v7 reference was
scored under the previous unversioned alias, so the 9-question deficit is
reported with that caveat). Arm-C is rejected for the final comparison;
**Genesis candidate frozen: v7** (dense turn retrieval + compact rendering).
All20 runs use fresh run ids and the pinned judge.

No tuning against these 200 final answers. If budget ends before all runs,
partial results are reported as incomplete, not extrapolated.
