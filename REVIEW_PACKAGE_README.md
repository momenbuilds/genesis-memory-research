# Project Genesis — review package (Phase 12)

This archive contains the research workspace (source, tests, raw results,
derivations, handoffs, compiled PDFs). No credentials are stored.

## Read these first
1. `PHASE_12_HANDOFF.md` — P0 correctness, local embeddings, conv-42 baselines,
   multi-conversation protocol, budget, honest limits.
2. `PHASE_12_ERRATA.md` — initial-state bug, coding/entropy, future usefulness,
   bit complexity, envelope scope.
3. `PROJECT_STATE.md` — compact resume state.
4. `phase12/CLAIMS_REGISTER.md` — every claim with status and evidence link.
5. `phase12/FINAL_MANUSCRIPT_OUTLINE.md` — final outline.
6. `phase12/CONV42_BASELINES.md`, `phase12/LOCAL_EMBEDDING.md`,
   `phase12/MULTI_CONVERSATION_PROTOCOL.md`.
7. `VERIFIED_PROOFS.tex`, `MEMORY_FORMATION_MATHEMATICS.tex`,
   `MATHEMATICAL_CONTRIBUTIONS.tex`; PDFs in `phase12/compiled/`.

## Tests and offline checks (no network)
```
python3 -B -m unittest discover -s tests     # 35 tests
python3 -B phase11/verify_offline.py         # Phase-10 stats + failure audit
python3 -B phase12/conv42_baselines.py       # matched conv-42 baselines
python3 -B phase12/run_multi_protocol.py     # dry run only
```
Phase-10 paired analysis is self-contained: `phase10/analyze_matched.py` reads
archived `phase10/memorybench/runs/*/report_summary.json`.

## What is NOT in the archive (by design)
- Public datasets and the MemoryBench checkout. LoCoMo sha256
  `79fa87e9…698ff4`; LongMemEval-S `d6f21ea9…c3a442`, repo commit
  `9e0b455f…43fc`. Phase-10/11/12 provider files are archived under the phase
  dirs.
- LLM/embedding caches, model weights (BGE/E5), and the cost ledger live in
  `.genesis-cache/` outside the repo; `GENESIS_LLM_CACHE`/`GENESIS_EMBED_CACHE`
  override.  Local ONNX environment: `.genesis-cache/env-onnx`.
- API keys: environment only (`EXPLABS_API_KEY`).
- The full multi-conversation protocol is not executed; projected ≈$0.72.
- Local embeddings were not adopted; reader-accuracy trade-off unmeasured.
