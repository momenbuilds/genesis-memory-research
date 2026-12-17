# Genesis Memory Research

Audited long-conversation memory research. This repository contains the code,
frozen protocols, run records, negative results, proofs and draft paper for the
Genesis memory project. It is a research log, not a product release.

**Status: final (Phase 18).**  Genesis v7 (compact dense turn retrieval) is
the frozen final architecture.  On the final matched all-ten-conversation
LoCoMo sample (200 questions) v7 scores 154/200 (77.0%) vs self-hosted
Supermemory 159/200 (79.5%): paired 10-15, sign p=0.424, conversation-cluster
bootstrap 95% CI [-5.0, 0.0] pp; **no competitive superiority is claimed**.
v7 uses 39% fewer context tokens (1,605 vs 2,636).  The Phase-18 structured
extraction arm-C scored 35/60 vs v7 44/60 on conv-41 dev60 and was rejected.
Final ledger $18.7878 (reconciled $18.9176, cap $19.6995).  See
`FINAL_RESEARCH_REPORT.md`, `SUPERMEMORY_COMPARISON.md`,
`FINAL_ARCHITECTURE.md`, `FINAL_SCIENTIFIC_CLAIMS.md` and
`genesis_research_paper.pdf`.

## What is actually demonstrated

| evaluation | system | result | context | notes |
|---|---|---|---|---|
| LoCoMo frozen six (120 q) | Genesis v7 | **86/120 (71.7%)** | 1,619 tok | cluster 95% CI [62.5, 82.5] |
| same | compact hybrid | 80/120 (66.7%) | 1,588 tok | paired 10–4, p=0.18 |
| same | RAG | 81/120 (67.5%) | 8,727 tok | paired 17–12, p=0.46 |
| LoCoMo conv-41 dev (60 q) | v7 / Supermemory local | 44/60 / 44/60 | 1,635 / 2,603 | paired 5–5, p=1.0 |
| Phase-14 dev (48 q, exposed) | v10 coverage compiler | offline gate failed | — | keep v7 |
| Phase-15 dev list (30 q, exposed) | v11 sentence multi-vector | 20/30 vs v7 14/30 | 1.21× | paired 1/7, p=0.070 |
| Phase-15 synthetic (50 q) | v11 router | 18/50 vs v7 19/50 | 2.47× | **invalid: erratum** |
| Phase-16 world eval | sentence vs turn | corrected: equal support | 300-word cap | **withdrawn (erratum)** |
| Phase-17 FactIndex | oracle records | 40/40 unique exact | index lookup | API test only |
| Phase-17 real extraction | 100 LoCoMo turns | precision .464 / recall .394 | — | vs Haiku reference |
| Phase-16 equal-char | v11 18/30 vs v7 14/30 | p=0.219 | equal chars | unconfirmed |

No state-of-the-art or competitor-win claim is made. The frozen six were used
for diagnosis after execution and are **not** an untouched confirmation set.
See `phase13/PHASE13_FAILURE_ANALYSIS.md` and `phase14/PRECOMMIT.md`.

## Why v7, and why candidates failed

v7 indexes each turn as a document `[date] speaker: text`, retrieves by dense
similarity, and sends a compact context to an unchanged reader. The largest
frozen error class was incomplete evidence coverage on list/count questions:
12 of 34 errors, every one with a strict subset of gold items in context.

Phase 14 tested a query-conditioned compiler (point lookup, enumeration,
temporal, composition) and simpler baselines. An offline gate required +10
points of gold-item coverage at ≤1.5× context. The compiler reached 44.8% vs
v7's 44.9%; fixed top-60 reached 51.9% but at 2.9× context. The gate failed, so
no paid v10 run was advanced.  Phase 15 then tested sentence multi-vector
indexing: strong on exposed development list questions, but it failed the
frozen synthetic held-out gate, so v7 remains the default.  That gate was later
invalidated by a generator attribution defect (`PHASE_15_BENCHMARK_ERRATUM.md`);
Phase 16 replaces it with a world-state benchmark.  Records:
`phase14/OFFLINE_RESULTS.md`, `phase15/REPRESENTATION_GRANULARITY_RESEARCH.md`,
`phase16/WORLD_BENCHMARK.md`.

## Repository layout

- `phase2/` … `phase14/` — chronological research records, protocols, ledgers
- `phase14/v10/memory_compiler.py` — reference query-conditioned implementation
- `src/` — audited LLM client, cache and cost ledger
- `tests/` — offline correctness tests (certificate, matrix, v10 routing)
- `paper/` — draft manuscript (not submitted)
- `research/` — index of phases and claims
- `examples/` — minimal memory SDK example
- `sdk/` — dependency-light BM25 memory SDK

## Install

Python 3.11+ is enough for tests, the SDK and offline analysis.

```bash
python -m venv .venv && . .venv/bin/activate
python -m unittest discover -s tests -q
python examples/minimal_memory_sdk.py
```

For the production v7 architecture, see `MODELS.md` and the Phase-13
MemoryBench patch (`phase13/memorybench_patch/`); the harness is a sibling
checkout, not vendored.  The Phase-15 multi-vector arm is implemented in
`phase15/representations/` and evaluated by `phase15/paid_full_router.py`.  Full benchmark reproduction needs a Node/Bun checkout of
[MemoryBench](https://github.com/supermemoryai/memorybench), an Experiential
Labs key (`EXPLABS_API_KEY`), and cached datasets. The key is read from the
environment and never stored.

## Quick start

```python
from sdk.genesis_memory import Memory
m = Memory()
m.add("2023-05-03", "Maria", "I adopted a dog named Pixie.")
print(m.search("What is Maria's dog called?", k=3))
```

## Reproducibility

- Paid calls are hash-cached and recorded in
  `../.genesis-cache/llm-cache/ledger.jsonl` (outside this repo).
- Frozen protocols are JSON with source and sample SHA-256 hashes.
- Offline diagnostics require no network.
- `phase14/EXPOSURE_LOG.md` records which conversations were used where.
- No API key, token or private credential is committed.

## Data and licensing

Code in this repository is **all rights reserved** pending the owner's license
decision; see `LICENSE`. Benchmark data is third-party and not covered by that
notice. LoCoMo is distributed under CC BY-NC 4.0; LongMemEval and MemoryBench
are MIT. See `THIRD_PARTY_NOTICES.md` before redistributing any data subset.

## Citation and security

See `CITATION.cff`, `SECURITY.md`, and `CONTRIBUTING.md`.
