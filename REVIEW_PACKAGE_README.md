# Project Genesis — review package (through Phase 4)

This archive contains the complete research workspace (source, tests, raw
results, derivations, handoffs). No credentials are stored in this archive.

## Read these first
1. `PHASE_4_HANDOFF.md` — verified math, corrected complexity, LongMemEval
   methodology, dev + held-out results, cost, claims (supported vs unsupported).
2. `PHASE_3_HANDOFF.md`, `PHASE_2_HANDOFF.md`, `DEEPSEEK_HANDOFF.md` — earlier phases.
3. `mathematics/phase4_derivations.tex` — corrected complexity + adaptive
   transition certificate theorem.
4. `education/phase4_beginner.md` — plain-language summary.

## What is NOT in the archive (by design)
- `LongMemEval` dataset (277 MB) and its repo checkout live outside the archive.
  Download: `longmemeval_s_cleaned.json`
  sha256 `d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442`
  from https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned
  Repo commit used: `9e0b455f4ef0e2ab8f2e582289761153549043fc`.
- LLM/embedding caches and the cost ledger live in `.genesis-cache/llm-cache/`
  outside the repo (`GENESIS_LLM_CACHE` overrides).
- API keys: read from environment only (`OPENCODE_API_KEY`, `EXPLABS_API_KEY`).

## Reproduce (no network for tests; cached for experiments)
```
python3 -B -m unittest discover -s tests            # 20 tests
python3 -B -m experiments.scripts.lmeval_run dev full,bm25_5,dense_5,hybrid_5,temporal_5,genesis,adaptive,confidence_adaptive
python3 -B -m experiments.scripts.lmeval_eval dev
python3 -B -m experiments.scripts.lmeval_analyze dev
# held-out: python3 -B -m experiments.scripts.lmeval_run heldout <systems>; lmeval_eval heldout
# figures:  .genesis-cache/env/bin/python -m experiments.scripts.figures_phase4 heldout
```
Frozen split: `results/statistics/lmeval_split.json` (dev=30, heldout=50,
question-level disjoint, previously-used q0–19 excluded). Protocol:
`results/statistics/lmeval_protocol.json`.

## Key raw outputs
- `results/raw/lmeval_dev.jsonl`, `lmeval_heldout.jsonl` (+ `_eval.jsonl`)
- `results/statistics/lmeval_heldout_summary.json`
- `results/figures/lmeval_heldout_{accuracy,pareto,by_type}.png`
- Phase 1–3 raw results in `results/raw/` and handoffs.
