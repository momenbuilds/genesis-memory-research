# Reproduce

Offline checks need only Python 3.11+ and the repository. Paid benchmark runs
need the external MemoryBench harness, a LoCoMo dataset copy, an API key in
`EXPLABS_API_KEY`, and the self-hosted Supermemory binary for the competitor
arm; none of these are committed here.

## Offline tests and final statistics

```bash
python3 -m unittest discover -s tests -v      # 70 tests, no network
python3 examples/minimal_memory_sdk.py        # tiny SDK example
python3 evaluation/reproduce_final.py         # recompute final 200-q statistics from archived rows
```

The archive is self-contained for these commands: final per-question rows are
in `evaluation/results/final_inputs.json`; cost accounting is in
`evaluation/results/cost_breakdown.json`. `evaluation/final_analysis.py` can
rebuild the same tables directly from MemoryBench run directories when the
harness checkout is available.

## Final matched evaluation

Data: LoCoMo `locomo10.json` (SHA-256
`79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4`). The
precommitted 200-question subset is `evaluation/data/locomo_all20.json`
(SHA-256 `5e9f58a18dc349a390b80b7fb46bc0b9863f4598648d58b338449d08cc9fdde7`).

Harness setup:

- Sibling `../memorybench` checkout at upstream commit `5d50af4`, with the
  provider registrations and checkpoint fixes recorded in
  `evaluation/memorybench_patch/`.
- Accounting proxy on `127.0.0.1:8799` forwarding to Experiential Labs and
  appending every paid call to `../.genesis-cache/llm-cache/ledger.jsonl`
  (outside the repository).
- Self-hosted `supermemory-server` v0.0.9 on `127.0.0.1:6767` over
  `../.genesis-cache/sm-data`, local `bge-base-en-v1.5` embeddings, with
  `OPENAI_BASE_URL` pointed at the accounting proxy for store extraction.
- Reader `deepseek-v4.1-flash-1214-uncensored`, judge
  `deepseek-v4.1-flash-1017`.

Final runs used for the reported results:

```bash
python3 evaluation/run_eval.py --system genesis7 \
  --data evaluation/data/locomo_all20.json --limit 200 \
  --run-id mb-p18-all20-genesis7 --concurrency 12 --ingest-concurrency 4 --force

python3 evaluation/run_eval.py --system supermemory_existing \
  --data evaluation/data/locomo_all20.json --limit 200 \
  --run-id mb-p18-all20-supermemory_existing --concurrency 12 --force
```

Development decision before the final runs: arm-C (`genesis_facts`) on the
disjoint conv-41 set (60 questions) with
`evaluation/data/conv-41_dev60.json`; result 35/60 vs v7 44/60. Extraction
artifacts for conv-26/30/41 are in `evaluation/data/facts/` and can be
rebuilt with `evaluation/extract_facts.py` (same extraction protocol).

Supermemory store synchronisation and verification:

```bash
python3 evaluation/sm_sync.py submit
python3 evaluation/sm_sync.py verify
python3 evaluation/sm_sync.py wait --stable 90
```

`evaluation/results/` contains the final per-question rows, summaries, ledger
snapshots, store verification and cost breakdown. `docs/proofs/` contains the
verified mathematical notes and compiled PDFs. Exact dataset and model hashes
that were used are recorded in `evaluation/PROTOCOL.md`.

## Environment

- Python 3.11+ for tests and analysis; Bun 1.3+ and Node for MemoryBench.
- Local model and dataset files, API keys, caches and the ledger live outside
  the repository (`../.genesis-cache/` on the author's machine).
- No API key or private credential is stored in the repository.
