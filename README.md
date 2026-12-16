# Genesis Memory Research

Audited long-conversation memory research. This repository contains the code,
frozen protocols, run records, negative results, proofs and draft paper for the
Genesis memory project. It is a research log, not a product release.

**Status:** Phase 14 (query-conditioned memory). The strongest validated system
is Genesis v7; Phase-14 candidates did not pass their precommitted gates.

## What is actually demonstrated

| evaluation | system | result | context | notes |
|---|---|---|---|---|
| LoCoMo frozen six (120 q) | Genesis v7 | **86/120 (71.7%)** | 1,619 tok | cluster 95% CI [62.5, 82.5] |
| same | compact hybrid | 80/120 (66.7%) | 1,588 tok | paired 10–4, p=0.18 |
| same | RAG | 81/120 (67.5%) | 8,727 tok | paired 17–12, p=0.46 |
| LoCoMo conv-41 dev (60 q) | v7 / Supermemory local | 44/60 / 44/60 | 1,635 / 2,603 | paired 5–5, p=1.0 |
| Phase-14 dev (48 q, exposed) | v10 coverage compiler | offline gate failed | — | keep v7 |

No state-of-the-art or competitor-win claim is made. The frozen six were used
for diagnosis after execution and are **not** an untouched confirmation set.
See `phase13/PHASE13_FAILURE_ANALYSIS.md` and `phase14/PRECOMMIT.md`.

## Why v7, and why v10 failed

v7 indexes each turn as a document `[date] speaker: text`, retrieves by dense
similarity, and sends a compact context to an unchanged reader. The largest
frozen error class was incomplete evidence coverage on list/count questions:
12 of 34 errors, every one with a strict subset of gold items in context.

Phase 14 tested a query-conditioned compiler (point lookup, enumeration,
temporal, composition) and simpler baselines. An offline gate required +10
points of gold-item coverage at ≤1.5× context. The compiler reached 44.8% vs
v7's 44.9%; fixed top-60 reached 51.9% but at 2.9× context. The gate failed, so
no paid v10 run was advanced and v7 remains the default. Full records:
`phase14/OFFLINE_RESULTS.md`.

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

Full benchmark reproduction needs a Node/Bun checkout of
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
