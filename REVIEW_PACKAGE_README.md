# Project Genesis — review package (Phase 11)

This archive contains the research workspace (source, tests, raw results,
derivations, handoffs). No credentials are stored.

## Read these first
1. `PHASE_11_HANDOFF.md` — correctness audit, latency/index study, independent
   conversation split, reproducibility, budget and honest limits.
2. `PHASE_11_ERRATA.md` — authoritative corrections (Fano, zero-state
   certificate, matrix recurrence, coding, sufficiency, extrema, novelty).
3. `PROJECT_STATE.md` — compact resume state.
4. `FINAL_ARCHITECTURE.md`, `COMPETITIVE_COMPARISON.md`,
   `PHASE_10_HANDOFF.md` — v7 architecture and matched Supermemory result.
5. `MATHEMATICAL_CONTRIBUTIONS.tex`, `VERIFIED_PROOFS.tex`,
   `MEMORY_FORMATION_MATHEMATICS.tex` — corrected mathematics.
6. `phase11/INDEPENDENT_SPLIT.md`, `phase11/LATENCY.md`,
   `phase11/FAILURES_CONV30.md` — Phase-11 evidence.

## Tests and offline checks (no network)
```
python3 -B -m unittest discover -s tests     # 31 tests
python3 -B phase11/verify_offline.py         # Phase-10 stats + failure audit
python3 -B phase11/latency_index.py          # cached vectors only
```
Phase-10 paired analysis is self-contained:
`python3 -B phase10/analyze_matched.py` reads archived
`phase10/memorybench/runs/*/report_summary.json` first.

## What is NOT in the archive (by design)
- Public datasets and the MemoryBench checkout are external. LoCoMo sha256
  `79fa87e9…698ff4`; LongMemEval-S `d6f21ea9…c3a442`, repo commit
  `9e0b455f…43fc`. MemoryBench is MIT; the Phase-10/11 provider files are
  archived under `phase10/memorybench/` and `phase11/memorybench/`.
- LLM/embedding caches and the cost ledger live in `.genesis-cache/llm-cache/`
  outside the repo (`GENESIS_LLM_CACHE` overrides).
- API keys: environment only (`EXPLABS_API_KEY`); no key is archived.
- The aborted RAG baseline on conv-42 produced no result; only its log and
  checkpoint are preserved and it is not used as evidence.
