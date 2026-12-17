<p align="center">
  <img src="assets/hero.svg" alt="Genesis — long-conversation memory, measured honestly. Final matched comparison: Genesis v7 154/200, Supermemory 159/200, p = 0.42, 39% less context." width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-final%20report-0f766e?style=flat-square" alt="Status: final report">
  <img src="https://img.shields.io/badge/offline%20tests-70%20passing-16a34a?style=flat-square" alt="70 offline tests passing">
  <img src="https://img.shields.io/badge/benchmark-LoCoMo%20·%2010%20conversations%20·%20200%20questions-4f46e5?style=flat-square" alt="LoCoMo 10 conversations, 200 questions">
  <img src="https://img.shields.io/badge/license-all%20rights%20reserved-64748b?style=flat-square" alt="License: all rights reserved">
  <a href="genesis_research_paper.pdf"><img src="https://img.shields.io/badge/paper-PDF-b91c1c?style=flat-square" alt="Read the paper"></a>
</p>

# Genesis Memory Research

**How much machinery do you actually need to remember a long conversation?**

Genesis is a public research log that tries to answer that with receipts. We built a deliberately small
memory system, tested it against heavier alternatives — including a real self-hosted Supermemory
engine — and published the scoreboard, the protocols, the costs, and everything that failed.

The final result is simple: **a statistical tie on accuracy, with very different cost profiles.**

| Final 200-question comparison | Genesis v7 | Self-hosted Supermemory |
|---|---:|---:|
| Overall accuracy | **154 / 200 · 77.0%** | **159 / 200 · 79.5%** |
| Multi-hop | 57 / 79 · 72.2% | 60 / 79 · 75.9% |
| Temporal | 76 / 86 · 88.4% | 76 / 86 · 88.4% |
| List / count | 15 / 28 · 53.6% | 17 / 28 · 60.7% |
| Context per question | **1,605 tokens** | 2,636 tokens |
| Mean search latency | 1.79 s | **0.87 s** |
| Build cost (new 203 docs) | **≈ $0 · no LLM extraction** | $7.93 · LLM extraction |

> **The honest headline:** Genesis does **not** beat Supermemory. It matches accuracy within noise
> (paired 10 wins · 15 losses · 175 ties, exact sign **p = 0.424**; conversation-cluster bootstrap 95% CI
> **[−5.0, 0.0] pp**) while sending **39% fewer tokens** per question. Supermemory is faster to query and
> persists its index; Genesis is far cheaper to build, simpler to inspect, and every retrieved line is a
> raw source turn with provenance.

<p align="center">
  <img src="assets/results.svg" alt="Final scoreboard: Genesis v7 77.0% vs Supermemory 79.5% across 200 questions, a statistical tie, and 39% fewer context tokens for Genesis." width="100%">
</p>

## The architecture: small on purpose

Genesis v7 is one idea taken seriously: **a conversation turn is already a good memory.**
Instead of rewriting turns into extracted facts, v7 keeps every turn intact, embeds it with its date and
speaker, retrieves the top 30 by dense similarity, and hands the reader a compact block of evidence.

<p align="center">
  <img src="assets/architecture.svg" alt="Genesis v7 architecture: ingest raw turns as [date] Speaker: text, embed with text-embedding-3-small, retrieve top 30 by dense cosine, render compact context (1,605 tokens per question), answer with the unchanged reader and judge." width="100%">
</p>

1. **Ingest** — one document per turn: `[2023-05-08] Caroline: I went to a support group yesterday…`
2. **Embed** — `text-embedding-3-small`; embeddings are cached by content hash outside the repo.
3. **Retrieve** — pure dense cosine, top 30. BM25 is removed from the ranking: at turn level it drowned
   semantic matches on multi-hop questions.
4. **Render** — compact `[date] speaker: text` lines only. No metadata JSON, no scores, no rewriting.
5. **Answer** — the unchanged LoCoMo reader prompt and judge. Nothing is tuned on the final questions.

**Why this one:** in our development tournament, every heavier idea either lost accuracy, lost on
cost/context, or failed to show a statistically meaningful gain. The final arm-C structured-extraction
system scored **35/60** on the disjoint development conversation versus v7's **44/60**, so it was rejected.
See [`FINAL_ARCHITECTURE.md`](FINAL_ARCHITECTURE.md) and [`NEGATIVE_RESULTS.md`](NEGATIVE_RESULTS.md).

## The cost picture

<p align="center">
  <img src="assets/cost.svg" alt="Cost comparison: query cost per question is essentially identical ($0.0039); Supermemory search is faster (0.87s vs 1.79s); context is 1,605 vs 2,636 tokens; Supermemory ingestion cost $7.93 for 203 new documents, Genesis extraction cost is about zero." width="100%">
</p>

Same question cost, very different build cost. Supermemory's ingestion is dominated by LLM memory-agent
extraction; Genesis embeds raw turns and skips extraction entirely. Supermemory's local embeddings make
query search about 2× faster in our setup. Full accounting: [`FINAL_COST_ANALYSIS.md`](FINAL_COST_ANALYSIS.md).

## What we kept — and what we rejected

Negative results are part of the product. Across development and frozen partitions, no candidate beat v7
significantly; several looked promising and then failed under matched evaluation.

| Candidate | Result | Decision |
|---|---|---|
| **Arm-C: LLM fact extraction + fact index** | dev 35/60 vs v7 44/60; 705 avg context tokens | Rejected |
| **v11: sentence-level multi-vector retrieval** | Phase-16 sentence gain withdrawn after a budget defect; unconfirmed | Not promoted |
| **v9: coverage retrieval + rewritten prompt** | dev 46/60 vs 44/60, p = 0.69 at 2.5× context | Not adopted |
| **v10: query-conditioned compiler** | failed the precommitted offline coverage gate | Stopped before paid run |
| **v12: rule-fact semantic memory** | tied v7 14/30 on the list pilot | Rejected |
| **RAG baseline** | frozen six 81/120 vs v7 86/120 at 5.4× context | Baseline only |
| **Local encoders** | fast, but no reader-level accuracy validation | Not adopted |

The frozen six-conversation partition (conv-43/44/47/48/49/50, 120 questions) remains preserved:
Genesis v7 **86/120 (71.7%)**, compact hybrid **80/120 (66.7%)**, RAG **81/120 (67.5%)**.
Details: [`phase13/PHASE13_FAILURE_ANALYSIS.md`](phase13/PHASE13_FAILURE_ANALYSIS.md),
[`NEGATIVE_RESULTS.md`](NEGATIVE_RESULTS.md), and [`FINAL_SCIENTIFIC_CLAIMS.md`](FINAL_SCIENTIFIC_CLAIMS.md).

## Why the comparison is fair

- **Same everything that matters:** all ten conversations, the same 200 precommitted questions, the same
  reader (`deepseek-v4.1-flash-1214-uncensored`), pinned judge (`deepseek-v4.1-flash-1017`), prompts,
  temperature, and top-30 retrieval budget.
- **Real Supermemory, not a reimplementation:** the self-hosted `supermemory-server` v0.0.9 binary with
  its local `bge-base-en-v1.5` embeddings, queried read-only through its native search endpoint.
- **Verified store fidelity:** exact namespace mapping (`locomo0..9` → all ten conversations), 272 session
  documents with canonical content matching the source, every document carrying extracted memories,
  and memory totals stable before evaluation. One pre-existing contaminated document was found, repaired,
  and documented.
- **No document-status shortcut:** Supermemory marks documents `done` before background memory agents
  finish. We checked per-document memories and waited for stability rather than trusting the status field.
- **Accounting is public and protected:** hash-cached paid calls, a shared ledger, a hard budget guard, and
  a pre-registered protocol. The unversioned judge alias began returning a provider BYOK error before the
  final runs; both systems were switched to the same pinned judge before any final 200-question run, and
  the amendment is recorded in [`phase18/PROTOCOL.md`](phase18/PROTOCOL.md).
- **What we did not do:** no tuning on the final 200 questions, no hidden subsetting, no state-of-the-art
  claim, and no opening of the sealed LongMemEval-S partition.

## Quick start

```bash
python -m venv .venv && . .venv/bin/activate
python -m unittest discover -s tests -q        # 70 offline tests, no network
python examples/minimal_memory_sdk.py          # tiny SDK example
python phase18/reproduce_final.py              # recompute the final 200-q stats from archived rows
```

The dependency-free SDK in [`sdk/genesis_memory.py`](sdk/genesis_memory.py) is illustrative (BM25 turn
store) and powers the CI example; the evaluated dense v7 architecture is described in
[`FINAL_ARCHITECTURE.md`](FINAL_ARCHITECTURE.md) and reproduced with the MemoryBench harness. Full
instructions, hashes, seeds, datasets and provider patches: [`REPRODUCE.md`](REPRODUCE.md).

```python
from sdk.genesis_memory import Memory

m = Memory()
m.add("2023-05-03", "Maria", "I adopted a dog named Pixie.")
m.add("2023-05-04", "John", "My car broke down again.")
print(m.search("What is Maria's dog called?", k=2))
# ['[2023-05-03] Maria: I adopted a dog named Pixie.', ...]
```

## Repository map

```
FINAL_RESEARCH_REPORT.md       everything, start here
FINAL_ARCHITECTURE.md          frozen v7 design + what was rejected
SUPERMEMORY_COMPARISON.md      final matched comparison + store verification
FINAL_BENCHMARK_RESULTS.csv    per-system / per-subset / per-conversation results
FINAL_COST_ANALYSIS.md         ledger breakdown and remaining budget
FINAL_SCIENTIFIC_CLAIMS.md     claim-by-claim status register
genesis_research_paper.pdf     compiled paper (LaTeX in paper/)
paper/                         manuscript source
phase18/                       final sprint: protocol, harness scripts, results,
                               checkpoint patch, extraction artifacts, store verify
phase13/ … phase17/            prior protocols, errata, negative results, proofs
tests/                         70 offline tests; offline-ci runs them on push
src/ sdk/ examples/            audited LLM client / ledger, minimal SDK, examples
assets/                        README illustrations (SVG)
```

## Paper, proofs, and review archive

- **Paper (PDF):** [`genesis_research_paper.pdf`](genesis_research_paper.pdf) — source at
  [`paper/genesis_research_paper.tex`](paper/genesis_research_paper.tex)
- **Full report:** [`FINAL_RESEARCH_REPORT.md`](FINAL_RESEARCH_REPORT.md)
- **Verified mathematics:** [`VERIFIED_PROOFS.tex`](VERIFIED_PROOFS.tex),
  [`MEMORY_FORMATION_MATHEMATICS.tex`](MEMORY_FORMATION_MATHEMATICS.tex),
  [`MATHEMATICAL_CONTRIBUTIONS.tex`](MATHEMATICAL_CONTRIBUTIONS.tex),
  [`phase17/EXTRACTION_UNCERTAINTY_MATH.tex`](phase17/EXTRACTION_UNCERTAINTY_MATH.tex),
  [`phase13/COVERAGE_MATH.tex`](phase13/COVERAGE_MATH.tex)
- **Review archive:** `genesis_final_review.zip` (self-contained offline tests and statistical
  reproduction; also in `~/Downloads/`)

## Data, license, citation

Code in this repository is **all rights reserved** pending the owner's license decision; see
[`LICENSE`](LICENSE). LoCoMo is CC BY-NC 4.0; LongMemEval and MemoryBench are MIT. See
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) before redistributing any data subset. No API keys,
tokens or private credentials are committed; the paid-call ledger and caches live outside the repository.

If you build on this work, cite it via [`CITATION.cff`](CITATION.cff). Contributions and security reports:
[`CONTRIBUTING.md`](CONTRIBUTING.md) · [`SECURITY.md`](SECURITY.md).

<p align="center"><sub>No state-of-the-art claims. No manufactured wins. Just protocols, receipts, and the result as measured.</sub></p>
