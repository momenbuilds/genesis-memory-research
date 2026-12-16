# Phase 13 handoff (resumed session)

Updated after resumption on 2026-12-16 (local Cairo). Read with
`PROJECT_STATE.md` and `phase13/PHASE13_FAILURE_ANALYSIS.md`.

## Verified accounting (checked against records, not conversation memory)

| item | USD | source |
|---|---|---|
| ledger at resumption | 5.596636 | `src/llm/cache.ledger_total()` |
| Phase-13 spend before resumption (5.5966 − 4.5697) | 1.0269 | phase12 ledger + live ledger |
| historical unlogged adjustment | +0.1298 | `PHASE_8_HANDOFF.md`, unchanged |
| reconciled at resumption | 5.7264 | sum |
| absolute cap | 19.6995 | `phase7/sm_proxy.py` BUDGET |
| conservative ledger guard | 19.44 | `GENESIS_LEDGER_CAP` default |
| phase-13 RAG batch deltas | +0.1197 (44), +0.1101 (47), +0.1127 (48), +0.1001 (49), +0.1043 (50) | ledger 6.1435 |
| ledger after RAG batch | 6.1435 | live; reconciled 6.2733 |

All figures in the resume prompt match the records. The guard leaves ≈13.72
USD of ledger headroom under 19.44.

## Completed experiments preserved

- Frozen six-conversation protocol fully executed for `genesis7` and
  `genesis_c`: **86/120 (71.7%)** vs **80/120 (66.7%)**; paired 10–4,
  sign p=0.1796; per-conversation v7 55–95%; conversation-cluster bootstrap
  95% CI **[62.5%, 82.5%]**.
- RAG baseline complete: 81/120 (67.5%), 8,727 context tokens, 2,316 ms
  search; per conversation 12/13/11/16/13/16.  Paired v7 vs RAG 17-12,
  sign p=0.458: no significant difference at 5.4x the context cost.
  Completed paid runs are never repeated.
- Compact hybrid records (`genesis_c`), including the conv-50 `genesis_c2`
  retry, are in `phase13/frozen_results.json`; do not re-run them.

## Why 71.7%

See `PHASE13_FAILURE_ANALYSIS.md`. The dominant mechanism is incomplete
evidence coverage on list/count questions (12/34 errors; all 12 had a strict
subset of gold items in context), then temporal granularity (9), then
missing named-entity/commonsense resolution (8), then true retrieval misses
(5). The reader is faithful; the retriever is not coverage-complete. This is
not tuned on the frozen partition.

## Development data (new, disjoint)

`phase13/dev_protocol.json`: conv-41, 60 questions selected by category before
any run (`conv-41` was never used in Phases 12–13). Runner:
`phase13/run_dev_protocol.py` with `GENESIS_SYSTEMS` and `GENESIS_DEV_TAG`.
The frozen six remain untouched until a single confirmation run after
development.

## Candidate architectures (dev-only)

- `genesis8`: v7 retrieval, rewritten reader prompt (exhaustive enumeration,
  count distinct events, absolute-date anchoring, grounded naming).
- `genesis9`: same prompt plus coverage retrieval — hybrid top-k ∪ ±2-turn
  session windows ∪ BM25 lexical sweep, deduplicated under a 14,000-character
  budget (`phase7`-style `coverageSearch` in the memorybench source, mirrored
  here conceptually). Theory: `phase13/COVERAGE_MATH.tex` (compiled PDF).

## Context configuration (OpenCode)

- Installed OpenCode: **1.18.35**.
- Global config `~/.config/opencode/opencode.json`: `compaction.auto=true`,
  `tail_turns=15`; `explabs/deepseek-v4.1-flash-1017` limit set to
  `context=128000`, `output=32768`. Backups written beside the config.
  `opencode.jsonc` got the same compaction block. Restart OpenCode for the
  change to take effect. Provider credentials/URLs untouched.

## Coding-agent cost

Agent inference is not in the experimental ledger (the ledger records only
benchmark/embedding calls through the accounting proxy). Track separately;
OpenCode model pricing is configured separately and must not be added to the
$19.6995 experimental cap.

## Next actions

1. RAG complete; analyze paired v7 vs RAG across six conversations.
2. Run dev arms on conv-41 (v7 reference, genesis8, genesis9), then decide
   whether coverage retrieval beats v7 at comparable tokens.
3. Local embedding validation on conv-41 (offline, free) with the ONNX venv.
4. Update manuscript, PROJECT_STATE, commit, then one frozen confirmation run.
