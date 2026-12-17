# Reproduce — commands for every key result

Environment: Python 3.15 (stdlib only for tests), Bun 1.3 + Node for
MemoryBench, matplotlib in `../.genesis-cache/env` for figures. All LLM calls use
Experiential Labs (`EXPLABS_API_KEY` in env); caches live in
`../.genesis-cache/llm-cache/` by SHA-256 of the request so repeats are free.
Budget guard: `GENESIS_BUDGET_USD=4.70`, proxy `GENESIS_LEDGER_CAP=4.70`
(reconciled estimate = ledger + $0.1298 unlogged historical MemoryBench runs).

## Tests (offline, free)
```
python3 -B -m unittest discover -s tests          # 35 tests
python3 -B phase8/identity_v2.py                  # identity replication (120 n=6 + scale)
```

## Recompute the analyses from archived raw data (offline, free)
```
python3 -B -m experiments.scripts.lmeval_analyze heldout
python3 -B -m experiments.scripts.lmeval_analyze p5conf
python3 -B -m experiments.scripts.lmeval_analyze p5dev
python3 -B phase9/reason_diag.py ...   # needs reader calls (cached after first run)
python3 -B -m phase9.recall_probe       # embeddings only (cached)
```

## LongMemEval-S (Phases 4–5)
```
python3 -B -m experiments.scripts.lmeval_run heldout full,bm25_5,...   # cached
python3 -B -m experiments.scripts.lmeval_eval heldout
```

## LoCoMo temporal pilot + Supermemory local (Phase 7)
```
python3 -B -m phase7.qa                    # 18 q × 7 arms (frozen protocol)
# start local Supermemory (binary in ../.genesis-cache/sm-bin) read-only/write
python3 -B -m phase7.sm_proxy              # accounting proxy (start first)
python3 -B -m phase7.sm_compare            # ingest + 18 q via /ns/locomo{0,1,2}
python3 -B phase8/sm_dump.py               # memory DB dump (read-only API)
```

## MemoryBench (Phases 7–9)
```
cd ../memorybench && bun install
OPENAI_API_KEY=$EXPLABS_API_KEY OPENAI_BASE_URL=http://127.0.0.1:8799/v1 \
  bun run src/index.ts run -p genesis  -b locomo -m deepseek-v4.1-flash-1214-uncensored -j deepseek-v4.1-flash -l 20 -r mb-genesis-20
# providers: genesis (hybrid+JSON), genesis_c (compact), genesis6 (selection+compact),
#            genesis7 (dense+compact), rag, supermemory, supermemory_existing, …
# reserved set: temporarily replace data/benchmarks/locomo/locomo10.json with conv-30 qa[20:40]
#   (backup/restore; source hash 79fa87e9…698ff4), same command with -r mb-res-<provider>
```
Note: MemoryBench answer calls use the OpenAI `/responses` path; the local proxy
accounts that path (patched Phase 8) — without the proxy they bypass the ledger.

## Phase 10 — matched Supermemory comparison (existing DB, no re-ingest)
```
# start accounting proxy, then the Phase-7 self-hosted store over its existing data
cd genesis && GENESIS_BUDGET_USD=4.70 GENESIS_LEDGER_CAP=4.70 python3 -B -m phase7.sm_proxy &
cd .. && SUPERMEMORY_DATA_DIR="$PWD/.genesis-cache/sm-data" SUPERMEMORY_PORT=6767 \
  SUPERMEMORY_HOST=127.0.0.1 OPENAI_BASE_URL=http://127.0.0.1:8799/v1 \
  OPENAI_API_KEY="$EXPLABS_API_KEY" OPENAI_MODEL=deepseek-v4.1-flash-1214-uncensored \
  SUPERMEMORY_DISABLE_TELEMETRY=1 SUPERMEMORY_NO_UPDATE_CHECK=1 SUPERMEMORY_NO_OPEN=1 \
  .genesis-cache/sm-bin/supermemory-server-darwin-x64 &

cd memorybench
# dev: full file, -l 20 = conv-26 q0-19
OPENAI_API_KEY="$EXPLABS_API_KEY" OPENAI_BASE_URL=http://127.0.0.1:8799/v1 \
  SUPERMEMORY_API_KEY="$(cat ../.genesis-cache/sm-data/api-key)" \
  SUPERMEMORY_BASE_URL=http://127.0.0.1:6767 \
  bun run src/index.ts run -p supermemory_existing -b locomo \
  -m deepseek-v4.1-flash-1214-uncensored -j deepseek-v4.1-flash -l 20 -r mb-p10-sm-dev
# reserved: swap in genesis/phase10/locomo_res20.json (conv-30 q20-39), run
#   -r mb-p10-sm-res, then restore locomo10.json and verify sha256.
cd ../genesis && python3 -B phase10/analyze_matched.py   # offline analysis
```
Provider contract and registration copies: `phase10/memorybench/README.md`.
The provider never posts documents; after the runs locomo0/1/2 still had
19/19/32 documents. Results: `phase10/MATCHED_SUPERMEMORY.md`.

## Phase 11 — corrections, offline audit, latency and independent split
```
python3 -B -m unittest discover -s tests          # 35 tests
python3 -B phase11/verify_offline.py              # Phase-10 stats + failure audit, no network
python3 -B phase11/latency_index.py               # cached-vector index study; refuses paid calls
python3 -B phase11/analyze_failures.py            # conv-30 q4/q11 development examples
```
Mathematical corrections: `PHASE_11_ERRATA.md`; corrected proofs in
`VERIFIED_PROOFS.tex` and `MEMORY_FORMATION_MATHEMATICS.tex`; regression tests in
`tests/test_certificate_nonnegative.py`, `tests/test_matrix.py`,
`tests/test_exact_extrema.py`, `tests/test_information_bounds.py`.
Independent split: `phase11/indep_split_manifest.json` (conv-42 q0-19), run
`mb-p11-indep-conv42b`; archive report in `phase11/memorybench/runs/`.  The first
attempt failed on an embedding timeout; the provider now caches embeddings
(`GENESIS_EMBED_CACHE`) and the successful run is the one reported.  The RAG
baseline was aborted and is not evidence.  Phase-10 paired analysis is now
self-contained: `phase10/analyze_matched.py` reads archived
`report_summary.json` files first (verified with `GENESIS_MB_RUNS=/nonexistent`).

## Phase 12 — independent verification, local embeddings, conv-42 baselines
```
python3 -B -m unittest discover -s tests             # 35 tests
python3 -B phase12/conv42_baselines.py               # matched dense/hybrid/RAG summaries
python3 -B phase12/run_multi_protocol.py             # dry-run only; refuses execution
# local embeddings (ONNX venv, external model cache):
/Users/.../memory/.genesis-cache/env-onnx/bin/python phase12/local_embedding.py
# compile final math (tectonic binary external; PDFs already in phase12/compiled):
/Users/.../memory/.genesis-cache/tectonic/tectonic --outdir phase12/compiled VERIFIED_PROOFS.tex
```
Local-embedding models are external (BGE-base ships with Supermemory Local;
BGE-small/E5-small downloaded once).  The archive carries code/results, not
weights.  Phase-12 claims/limits: `phase12/CLAIMS_REGISTER.md`,
`phase12/CONV42_BASELINES.md`, `phase12/LOCAL_EMBEDDING.md`.
Multi-conversation protocol is frozen but **not executed** (projected ≈$0.72).

## Figures
```
../.genesis-cache/env/bin/python -B phase9/figures_phase9.py
```

## Provenance / checksums
- LoCoMo: `../.genesis-cache/locomo7.json` sha256
  `79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4`.
- LongMemEval-S cleaned: sha256 `d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442`,
  repo commit `9e0b455f4ef0e2ab8f2e582289761153549043fc`.
- MemoryBench repo cloned at Phase 7; Supermemory local binary `server-v0.0.9`
  darwin-x64 sha256 `c1e6f60ddcee243dece33d8888f49c3daf3401429e89f16b9d1b0cdd2bf403a3`.
- Seeds: `phase7/seed.sha256` (original, blocked); `phase8/seed_v2.sha256`
  precommitted, `phase8/seed_v2.txt` revealed.
- Split manifests: `results/statistics/lmeval_split.json`,
  `lmeval_split_p5.json`; protocol `lmeval_protocol.json`.

## Phase 18 — final comparison (offline reproduction)

```
python3 -B -m unittest discover -s tests       # includes Phase-18 artifact/final tests
python3 -B phase18/reproduce_final.py           # recompute final 200-q statistics from archived rows
python3 -B phase18/final_analysis.py            # requires sibling MemoryBench run dirs
```

Paid evaluation runner used for the final runs (swaps/restores the dataset and
records exact ledger deltas):
```
python3 -B phase18/run_eval.py --system genesis7 --data phase18/data/locomo_all20.json \
  --limit 200 --run-id mb-p18-all20-genesis7 --concurrency 12 --ingest-concurrency 4 --force
python3 -B phase18/run_eval.py --system supermemory_existing --data phase18/data/locomo_all20.json \
  --limit 200 --run-id mb-p18-all20-supermemory_existing --concurrency 12 --force
```
Supermemory store synchronization/verification (`localhost:6767`, self-hosted
v0.0.9 binary, accounting proxy): `python3 -B phase18/sm_sync.py submit|verify|wait`.
Final ledger snapshots: `phase18/results/ledger_*.json`; cost breakdown:
`phase18/results/cost_breakdown.json`. Archive is self-contained for offline
tests and statistical reproduction (final per-question rows are in
`phase18/results/final_inputs.json`).
