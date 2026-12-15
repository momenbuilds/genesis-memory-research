# PROJECT_STATE — Genesis (updated 2026-12-16, Cairo)

Compact resume file. Read this first; then only the handoff for the current
phase. Historical detail lives in `PHASE_2..10_HANDOFF.md` and the phase dirs.

## Current milestone

**Phase 10 complete (matched 40-question Supermemory comparison).** Branch
`deepseek-phase10` from the Phase-9 tip. Full method/results:
`PHASE_10_HANDOFF.md`, `phase10/MATCHED_SUPERMEMORY.md`.

- Priority was: compare Genesis v7 against the **actual self-hosted
  Supermemory** on the same 20 dev + 20 reserved MemoryBench LoCoMo questions,
  using its **existing database**, with **no re-ingestion**. Done.
- Read-only provider `supermemory_existing` (MemoryBench): ingest is a no-op,
  search maps conv-26→locomo0, conv-30→locomo1. Document counts unchanged
  (19/19/32); all docs `done`.
- Same reader (`deepseek-v4.1-flash-1214-uncensored`), judge
  (`deepseek-v4.1-flash`), prompts and `searchLimit=30`.

## Current strongest architecture

**Genesis v7 = dense-only turn retrieval + compact `[date] speaker: text`
rendering + unchanged reader.** Retired: BM25 in turn ranking, certificate
gating, adaptive expansion, v6 selection/neighbours, ledger/two-pass layers,
executable memory, interaction bonuses. See `FINAL_ARCHITECTURE.md`;
mathematics in `MATHEMATICAL_CONTRIBUTIONS.tex` / `VERIFIED_PROOFS.tex`.

## Latest results (all matched, MemoryBench LoCoMo)

| set | Genesis v7 | Supermemory local | ctx tokens G/S | search ms G/S |
|---|---|---|---|---|
| dev 20 (conv-26 q0-19) | 18/20 (0.90) | 16/20 (0.80) | 1,614 / 2,446 | 3,990 / 145 |
| reserved 20 (conv-30 q20-39) | 18/20 (0.90) | 18/20 (0.90) | 1,728 / 3,089 | 3,007 / 70 |
| pooled | 36/40 | 34/40 | — | — |

Paired: dev 3–1, reserved 0–0 (same 18 questions; both miss conv-30-q4/q11),
pooled 3–1, exact sign p=0.625. **No statistically detectable difference.**
Genesis uses 34–44% fewer reader tokens; Supermemory search is 21–43× faster
(local embeddings). This is a tie within noise, not a win claim.

Earlier: 18-question temporal pilot tied 18/18; LongMemEval-S held-out
hybrid_10 45/50, confirmatory CoT 57/60 (see `MASTER_EXPERIMENT_RESULTS.csv`).

## Decisions / invariants

- Experiential Labs only; all calls through the accounting proxy or
  `src/llm/cache`; caches and guards preserved.
- Never re-ingest the Supermemory store; never tune on held-out/reserved data.
- Immutable protocols/evidence are append-only; new run ids for new runs.
- Spending guard: proxy `GENESIS_LEDGER_CAP=4.70`; direct `BUDGET_USD=4.70`.
  Reconciled ceiling stays below the $5 absolute cap.

## Budget

| item | USD |
|---|---|
| ledger now | **4.3445** |
| historical unlogged estimate | +0.1298 |
| reconciled estimate | **4.4743** |
| remaining to $5 | **≈0.5257** |

Phase-10 ledger spend: 0.1252 (40 reader/judge questions; actual judge/reader
completions ran above the $0.03 estimate). Details:
`phase10/ledger_phase10.json`.

## Remaining tasks

- None required for the Phase-10 priority. Optional: larger n or a second
  reader on the same store; a matched LongMemEval comparison; fold the Phase-10
  tie into the paper text (comparison doc already updated).
- Do not start paid work that would push ledger past 4.70.

## Branch note

The Phase-9 commit `bd420f9` was actually made on `deepseek-phase7`; no
`deepseek-phase9` branch existed. Phase 10 created `deepseek-phase9` at that
commit and works on `deepseek-phase10`. Previous branches and artifacts are
untouched.
