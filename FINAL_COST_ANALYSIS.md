# Final cost analysis

All experimental spend is recorded by the local accounting proxy and
`src/llm` cache in `../.genesis-cache/llm-cache/ledger.jsonl` (outside the
repository). Coding-agent inference is billed separately under the owner's
authorization and is excluded from the experimental ledger. No paid request
was repeated when cached; the only repeat-like work was the forced
re-ingestion/re-extraction of 16 recently completed Supermemory documents
after a server restart, documented below.

## Final reconciliation (2026-12-17)

| item | USD |
|---|---|
| Phase-17 ending ledger | 8.4387 |
| Phase-18 spend | 10.3491 |
| **Final raw ledger** | **18.7878** |
| Historical unlogged adjustment | +0.1298 |
| **Reconciled total** | **18.9176** |
| Absolute cumulative cap | 19.6995 |
| **Remaining to absolute cap** | **0.7819** |
| Conservative raw ledger guard | 19.44 |
| **Remaining under raw guard** | **0.6522** |
| Ledger calls (cumulative) | 17,022 (see ledger) |

The hard guard was never exceeded. The final ledger is within the
conservative guard by $0.652 and within the absolute cap (including the
$0.1298 historical adjustment) by $0.782. No further paid calls are planned.

## Phase-18 spend breakdown

| activity | USD | evidence |
|---|---|---|
| Fact extraction + diagnostics (conv-26 0.1834, conv-30 0.1421, conv-41 0.2565, partial conv-42 0.0230 = 0.6051; Phase-18 diagnostics increment 0.0394) | 0.6448 | `phase18/data/facts/*.json`, `phase17/results/extraction_diagnostics.json` |
| Supermemory store LLM memory-agent extraction (new/repair docs; window 15:41–16:23; local embeddings free) | 7.9272 | ledger window; proxy `phase7/sm_proxy.py` |
| Arm-C conv-41 dev60 (reader 0.0339, pinned judge 0.1771, embeddings 0.0012 incl. aborted attempt; failed judge calls cost 0) | 0.2121 | `ledger_mb-p18-dev-conv41-genesis_facts*.json` |
| Final all20 Genesis v7 (reader 0.1510, judge 0.6251, embeddings 0.000009) | 0.7761 | `ledger_mb-p18-all20-genesis7.json` |
| Final all20 Supermemory existing (reader 0.1927, judge 0.5900, local embeddings 0) | 0.7826 | `ledger_mb-p18-all20-supermemory_existing.json` |
| Probes/rounding | 0.0063 | ledger |
| **Total Phase 18** | **10.3491** | `phase18/results/cost_breakdown.json` |

## Unit economics

- Final query cost per question (200 q): Genesis $0.00388; Supermemory
  $0.00391. Almost all of this is reader/judge inference shared by the
  matched harness.
- Supermemory ingestion: ~$7.93 for 203 newly submitted session documents
  (≈$0.039/doc) in this environment, on top of the Phase-7 store build for
  the existing 69 documents. Genesis v7 extraction cost is $0; turn embeddings
  use `text-embedding-3-small` at $0.02/M tokens (≈$0.003 for 5,582 turns, and
  effectively $0 incrementally from the cache).
- Storage: Supermemory encrypted data directory 42 MB (426 MB including bundled
  runtime/models); Genesis embedding cache 321 MB for 7,782 vectors (shared
  across phases; retrieval index itself is in-memory per run).

## Accounting amendments

1. The unversioned judge alias `deepseek-v4.1-flash` returned HTTP 400 BYOK
   before the final runs. The pinned `deepseek-v4.1-flash-1017` (same price
   table) was used for all final runs and for arm-C dev judging; the failed
   judge calls cost $0.
2. Model probe calls used to diagnose the BYOK error cost <$0.001 and are in
   the probes/rounding line.
3. Prior phases' reserved final reserve was spent by the final evaluation,
   leaving the amounts above; LongMemEval-S remained sealed and unspent.
