# Final comparison protocol

Precommitted before the final 200-question runs, with one pre-run amendment
recorded below.

## Data

- Dataset: LoCoMo `locomo10.json`, SHA-256
  `79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4`.
- Sample: first 20 original questions of all ten conversations (200 questions),
  `evaluation/data/locomo_all20.json`, SHA-256
  `5e9f58a18dc349a390b80b7fb46bc0b9863f4598648d58b338449d08cc9fdde7`.
- Fixed composition: multi-hop 79, temporal 86, open-domain 31, single-hop 4.
  The list/count subset uses a question-only rule defined before the runs:
  questions starting with "what / which / how many" that either ask "how many"
  or name an item category; 28 questions.

## Systems (frozen before the final runs)

- **Genesis v7**: dense-only turn retrieval (`text-embedding-3-small`), compact
  `[date] speaker: text` rendering, unchanged LoCoMo reader/judge harness.
- **Supermemory**: actual self-hosted `supermemory-server` v0.0.9 binary with
  local `bge-base-en-v1.5` embeddings over an encrypted local store, one
  namespace per conversation (`locomo0..9` = conv-26/30/41/42/43/44/47/48/49/50),
  one document per session, queried read-only via `/ns/{ns}/search` with
  `limit=30` and its own formatter. Existing valid documents are never
  re-ingested.

Genesis candidate selection used only the disjoint conv-41 development set (60
questions). Arm-C (`genesis_facts`: DeepSeek V4.1 Flash fact extraction + fact
index + coverage raw fallback) scored **35/60** (58.3%) vs v7 **44/60** (73.3%)
at 705 vs 1,635 average context tokens. Arm-C was rejected and **v7 frozen**
before any final 200-question run.

## Matched harness

- Reader `deepseek-v4.1-flash-1214-uncensored`, judge
  `deepseek-v4.1-flash-1017` (pinned version), temperature 0, same LoCoMo
  answer/judge prompts, same 30 results, same 200 questions, same harness.
- Every paid call runs through the accounting proxy into one ledger with a hard
  guard at $19.44 (raw). Ledger snapshots before/after each run attribute
  reader, judge and embedding costs by model.

## Amendment before final runs

The unversioned judge alias `deepseek-v4.1-flash` began returning an HTTP 400
provider BYOK error after the arm-C development answers were collected, before
either final run started. Both final systems were switched to the pinned
versioned judge `deepseek-v4.1-flash-1017` (same published price table).
Reader, prompts, questions, retrieval settings and accounting were unchanged.

## Outcomes

Primary: overall accuracy across 200 questions, paired by question (wins,
losses, ties; exact sign test; 10,000-draw conversation-cluster bootstrap 95%
CI, seed 31415). Secondary: question-type accuracy, list/count accuracy, mean
context tokens, mean search/answer/total latency, and costs.

No tuning against the 200 final answers. The sealed LongMemEval-S partition was
not opened.
