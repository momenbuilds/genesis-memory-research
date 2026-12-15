# PHASE_10_HANDOFF — matched 40-question Supermemory comparison

Author: DeepSeek (takeover agent) · branch `deepseek-phase10` (from the Phase-9
tip) · 2026-12-16

## 0. Budget (absolute cap $5)

| item | USD |
|---|---|
| Phase-9 reconciled end | 4.3491 |
| Phase-10 ledger spend (125 logged calls: 44 reader, 81 judge) | +0.1252 |
| **ledger now** | **4.3445** |
| historical unlogged MemoryBench estimate (fixed) | +0.1298 |
| **reconciled estimate** | **4.4743** |
| remaining | ≈ **0.5257** |

Guard unchanged: proxy `GENESIS_LEDGER_CAP=4.70`; direct scripts
`GENESIS_BUDGET_USD=4.70` (reconciled ceiling 4.8298 < 5.00). Services were
stopped after the runs. See `phase10/ledger_phase10.json`.

## 1. Objective and method

Phase 9 left one explicit open item: a **matched** comparison of Genesis v7
against the **actual self-hosted Supermemory** on the same 20 dev + 20 reserved
MemoryBench LoCoMo questions, using the existing Supermemory database, with **no
re-ingestion**.

Performed exactly that:

- **Store**: Phase-7 self-hosted `supermemory-server` v0.0.9 over
  `../.genesis-cache/sm-data`; namespaces `locomo0` (conv-26), `locomo1`
  (conv-30). Server opened the existing store; document counts after the runs
  were unchanged (19/19/32) and every document was `done`.
- **Provider**: new MemoryBench provider `supermemory_existing` is read-only —
  `ingest` returns session ids and never posts a document; `awaitIndexing` is a
  no-op; `search` calls the local `/ns/{namespace}/search`. Results use
  Supermemory's own `formatContext`.
- **Matched harness**: same benchmark file, reader
  `deepseek-v4.1-flash-1214-uncensored`, judge `deepseek-v4.1-flash`, LoCoMo
  reader/judge prompts, `searchLimit=30`, and readers/judges via the accounting
  proxy. Only the memory provider differs (as it must).
- **Questions**: dev = conv-26 q0-19; reserved = conv-30 q20-39. The reserved
  run uses the same trimming convention as Phase 9 (trimmed file, question ids
  q0-19; mapping to original q20-39 is in
  `phase10/matched_manifest.json`). Original dataset sha256
  `79fa87e9…698ff4` was verified before and restored after the swap.

## 2. Result

| split | system | correct | acc | multi-hop | temporal | avg ctx tokens | mean search |
|---|---|---|---|---|---|---|---|
| dev 20 | Genesis v7 | 18/20 | 0.90 | 7/8 | 9/10 | 1,614 | 3,990 ms |
| dev 20 | Supermemory local | 16/20 | 0.80 | 6/8 | 8/10 | 2,446 | 145 ms |
| reserved 20 | Genesis v7 | 18/20 | 0.90 | 4/6 | 13/13 | 1,728 | 3,007 ms |
| reserved 20 | **Supermemory local** | **18/20** | **0.90** | 4/6 | 13/13 | 3,089 | 70 ms |

Paired discordance:

- dev: Genesis 3 wins / 1 loss / 16 ties (exact sign p = 0.625)
- reserved: 0 wins / 0 losses / 20 ties (p = 1.000) — the same 18/20 questions,
  both missing conv-30-q4 and conv-30-q11 (multi-hop)
- pooled: 3 / 1 / 36 (p = 0.625); totals Genesis 36/40 vs Supermemory 34/40

**No statistically detectable difference.** Genesis v7 uses 34–44% fewer
reader-context tokens; Supermemory's search is 21–43× faster because its
embeddings are local (Genesis includes a network embedding round-trip).
Supermemory's extracted memories are more verbose, not more accurate here.

Honest reading: this is a **tie within noise**, not a Genesis win and not a
Supermemory win. It resolves the Phase-9 open item and replaces "not run" with
measured evidence. It does not change the v7 architecture.

## 3. Files

- `phase10/MATCHED_SUPERMEMORY.md` — human-readable result.
- `phase10/matched_results.json` — per-question paired rows, by-type, tokens,
  latency, discordance and exact sign tests.
- `phase10/analyze_matched.py` — offline recomputation from the reports.
- `phase10/ledger_phase10.json` — budget reconciliation.
- `phase10/matched_manifest.json` — dev/reserved question mapping and source
  hash.
- `phase10/locomo_res20.json` — the trimmed reserved input (conv-30 q20-39).
- `phase10/run_dev.log`, `phase10/run_res.log` — run logs (namespace reuse
  visible; no ingest).
- `phase10/memorybench/` — provider source, registration-file copies and report
  summaries; `README.md` explains the read-only contract.
- MemoryBench runs live in `../memorybench/data/runs/mb-p10-sm-dev` and
  `mb-p10-sm-res` (full reports + checkpoints).
- Updated: `MASTER_EXPERIMENT_RESULTS.csv` (2 rows), `COMPETITIVE_COMPARISON.md`,
  `FINAL_ARCHITECTURE.md`, `REPRODUCE.md`, `DECISION_LOG.md`, `PROJECT_STATE.md`.

## 4. Repro (after starting the existing store; no ingest)

```bash
# proxy (accounting guard)
cd genesis
GENESIS_BUDGET_USD=4.70 GENESIS_LEDGER_CAP=4.70 python3 -B -m phase7.sm_proxy &

# existing store
cd ..
SUPERMEMORY_DATA_DIR="$PWD/.genesis-cache/sm-data" SUPERMEMORY_PORT=6767 \
SUPERMEMORY_HOST=127.0.0.1 OPENAI_BASE_URL=http://127.0.0.1:8799/v1 \
OPENAI_API_KEY="$EXPLABS_API_KEY" OPENAI_MODEL=deepseek-v4.1-flash-1214-uncensored \
SUPERMEMORY_DISABLE_TELEMETRY=1 SUPERMEMORY_NO_UPDATE_CHECK=1 SUPERMEMORY_NO_OPEN=1 \
.genesis-cache/sm-bin/supermemory-server-darwin-x64 &

# dev run (full file, first 20 questions = conv-26 q0-19)
cd memorybench
OPENAI_API_KEY="$EXPLABS_API_KEY" OPENAI_BASE_URL=http://127.0.0.1:8799/v1 \
SUPERMEMORY_API_KEY="$(cat ../.genesis-cache/sm-data/api-key)" \
SUPERMEMORY_BASE_URL=http://127.0.0.1:6767 \
bun run src/index.ts run -p supermemory_existing -b locomo \
  -m deepseek-v4.1-flash-1214-uncensored -j deepseek-v4.1-flash -l 20 -r mb-p10-sm-dev

# reserved run: swap in phase10/locomo_res20.json, run with -r mb-p10-sm-res,
# restore the original file and verify its sha256.

cd ../genesis && python3 -B phase10/analyze_matched.py   # offline
```

## 5. Honest status / remaining

- Priority complete: matched 40-question comparison against actual self-hosted
  Supermemory, existing DB, no re-ingestion.
- Not claimed: beating Supermemory; SOTA; large-n significance. n=40 total, one
  reader, one judge, one run.
- Optional future work: larger n or a second reader on the same store; a
  matched LongMemEval run; integrating this tie into the paper's comparison
  section (already reflected in `COMPETITIVE_COMPARISON.md`).
