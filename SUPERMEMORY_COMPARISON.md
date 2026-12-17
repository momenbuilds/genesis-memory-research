# Genesis v7 vs self-hosted Supermemory — final matched comparison

Date: 2026-12-17. Precommit: `evaluation/PROTOCOL.md` (plus pre-run judge amendment).
No tuning against these 200 final questions.

## Design

- **Questions:** first 20 original LoCoMo questions in each of all ten
  conversations = 200 questions (`evaluation/data/locomo_all20.json`, SHA-256
  `5e9f58a18dc349a390b80b7fb46bc0b9863f4598648d58b338449d08cc9fdde7`;
  source `locomo10.json` SHA-256 `79fa87e9…698ff4`). Identical question sets,
  reader, prompts, search limit 30 and judge for both systems.
- **Reader/judge:** `deepseek-v4.1-flash-1214-uncensored` /
  `deepseek-v4.1-flash-1017` (pinned versioned alias after the unversioned
  alias returned BYOK HTTP 400 before final runs; no final run existed yet).
- **Genesis v7:** dense-only turn retrieval (`text-embedding-3-small`),
  compact `[date] speaker: text` context. Run `mb-p18-all20-genesis7`.
- **Supermemory:** real self-hosted `supermemory-server` v0.0.9 binary at
  `localhost:6767` over `.genesis-cache/sm-data`, local
  `bge-base-en-v1.5` embeddings, read-only native `/ns/{ns}/search`.
  Run `mb-p18-all20-supermemory_existing`.

## Supermemory store fidelity

| check | result |
|---|---|
| dataset hash | exact (`79fa87e9…698ff4`) |
| namespace mapping | locomo0..9 → conv-26/30/41/42/43/44/47/48/49/50 |
| docs per namespace | 19/19/32/29/29/28/31/30/25/30 = 272 |
| document IDs exact | 10/10 namespaces |
| canonical content matches source | 272/272 (one trailing-space difference normalized) |
| status | all documents `done` |
| memory extraction completeness | every document has ≥1 memory; total 4,856 memories stable 90 s; all 10 namespaces >0 |
| re-ingestion avoided | valid existing docs skipped; one contaminated `locomo0/session_1` repaired and re-extracted |
| server mode | local binary, local embeddings; LLM extraction via accounting proxy |

The earlier store confound was honored: document status `done` is not
extraction completion. Completion was verified via per-document
`include=memories`, zero-memory checks, and stable memory totals
(`evaluation/results/sm_verify.json`, `sm_store_state.json`, `sm_snapshot.json`).

## Results

| metric | Genesis v7 | Supermemory | note |
|---|---|---|---|
| overall | **154/200 (77.0%)** | **159/200 (79.5%)** | paired 10–15, sign p=0.4244 |
| multi-hop (c1) | 57/79 (72.2%) | 60/79 (75.9%) | 8–11, p=0.648 |
| temporal (c2) | 76/86 (88.4%) | 76/86 (88.4%) | 1–1, p=1.0 |
| open-domain (c3) | 17/31 (54.8%) | 19/31 (61.3%) | 1–3, p=0.625 |
| single-hop (c4) | 4/4 (100%) | 4/4 (100%) | tied |
| list/count (28 q) | 15/28 (53.6%) | 17/28 (60.7%) | 2–4, p=0.688 |
| avg context tokens | **1,605** | 2,636 | Genesis −39.1% |
| mean search latency | 1,786 ms | **874 ms** | remote dense vs local bge |
| mean answer latency | 5,925 ms | 5,125 ms | reader |
| mean total/question | 22,616 ms | 17,397 ms | incl. judging |
| SHA-256 data | identical | identical | 200 questions |

Win/loss/ties: 10/15/175; accuracy difference (Genesis − Supermemory)
−2.5 pp; 10,000-draw conversation-cluster bootstrap 95% CI **[-5.0, 0.0] pp**
(seed 31415). Per-conversation Genesis–Supermemory: 17–17, 18–20, 16–16,
15–16, 11–10, 14–14, 13–14, 19–19, 15–16, 16–17.

## Costs and storage

- **Query costs (200 questions):** Genesis $0.7761 (reader $0.1510, judge
  $0.6251, new embeddings $0.000009); Supermemory $0.7826 (reader $0.1927,
  judge $0.5900; local embeddings $0).
- **Ingestion:** Supermemory final-evaluation new-document LLM extraction window
  measured **$7.9272** for 203 submitted docs (including the repaired session;
  16 recently completed docs were retried after a server restart). Genesis v7
  performs no LLM extraction; all turn embeddings were already cached from
  earlier runs (incremental new embedding cost $0.000009 in the final run;
  full 5,582-turn embedding build cost is negligible at $0.02/M tokens).
- **Storage:** Supermemory encrypted store `sm-data/data` = 42 MB
  (`sm-data` with bundled runtime/models = 426 MB); Genesis persistent
  embedding cache = 321 MB for 7,782 cached vectors (shared across runs).
  Genesis index is in-memory per run; Supermemory database persists on disk.

## Verdict

Supermemory is **not beaten**. It is nominally +2.5 pp on the final 200-question
all-conversation set with no statistically detectable difference; it is also
faster at query time and more persistent, at the cost of a large
LLM-extraction ingestion bill. Genesis v7's countervailing advantages are
39% lower context tokens, no extraction pipeline, deterministic turn-level
provenance, and much lower ingestion cost. The honest scientific conclusion is
**competitive parity with different cost profiles**, not competitive
superiority. This repeats all prior development and frozen-partition evidence.
