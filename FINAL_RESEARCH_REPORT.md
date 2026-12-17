# Project Genesis — Final Research Report

**Date:** 2026-12-17 · **Status:** final
**Public repository:** https://github.com/momenbuilds/genesis-memory-research
**Final architecture:** Genesis v7 (dense turn retrieval + compact context)
**Final competitive verdict:** **No Genesis superiority.** On the final matched
all-ten-conversation LoCoMo comparison, Genesis v7 is 154/200 (77.0%) and
self-hosted Supermemory is 159/200 (79.5%). The difference is not significant
(paired 10 wins / 15 losses / 175 ties, exact sign p = 0.4244; conversation
cluster bootstrap 95% CI for the difference [-5.0, 0.0] percentage points).
Genesis uses 39.1% fewer context tokens (1,605 vs 2,636 per question).

## 1. Final matched comparison

Data: the first 20 original questions of **all ten** LoCoMo conversations
(200 questions; conv-26/30/41/42/43/44/47/48/49/50), fixed before the final
runs in `evaluation/PROTOCOL.md` and `evaluation/data/locomo_all20.json`
(SHA-256 `5e9f58a18dc349a390b80b7fb46bc0b9863f4598648d58b338449d08cc9fdde7`;
source LoCoMo SHA-256 `79fa87e9…698ff4`).

Matched harness: same reader `deepseek-v4.1-flash-1214-uncensored`, same
pinned judge `deepseek-v4.1-flash-1017` (amended before final runs; see below),
same LoCoMo prompts, same 30 retrieved results, temperature 0, same MemoryBench
checkout, same accounting proxy.

| system | correct | accuracy | Wilson 95% | avg context tok | mean search ms | mean answer ms | mean total ms |
|---|---|---|---|---|---|---|---|
| Genesis v7 (dense turn + compact) | 154/200 | **77.0%** | [70.7, 82.3] | **1,605** | 1,786 | 5,925 | 22,616 |
| Supermemory v0.0.9 self-hosted | 159/200 | **79.5%** | [73.4, 84.5] | 2,636 | 874 | 5,125 | 17,397 |

List/count subset (28 questions, precommitted question-only definition): Genesis
15/28 (53.6%), Supermemory 17/28 (60.7%). Subgroup paired tests:
multi-hop 57/79 vs 60/79 (8–11, p=0.648); temporal 76/86 vs 76/86 (1–1,
p=1.0); open-domain 17/31 vs 19/31 (1–3, p=0.625); single-hop 4/4 vs 4/4;
list/count 15/28 vs 17/28 (2–4, p=0.688). Per-conversation: conv-26 17–17,
conv-30 18–20, conv-41 16–16, conv-42 15–16, conv-43 11–10, conv-44 14–14,
conv-47 13–14, conv-48 19–19, conv-49 15–16, conv-50 16–17 (Genesis–Supermemory).
No conversation favors Genesis significantly; the nominal Supermemory edge is
small and within sampling noise.

### Supermemory fidelity checks

- Mapping: `locomo0..9` = conv-26, conv-30, conv-41, conv-42, conv-43,
  conv-44, conv-47, conv-48, conv-49, conv-50; one document per session,
  the established session-document format, verified by document IDs and canonical content
  against the source dataset hash (`evaluation/results/sm_verify.json`).
- One pre-existing contamination was found and repaired: `locomo0/session_1`
  began with a stray `Chat session on 2022-01-01. Alice: hello.` section. The
  document was deleted and re-ingested from the canonical source; all ten
  namespaces then matched exactly (one content comparison differs only by a
  trailing space).
- Ingestion/extraction: all 272 session documents across the ten namespaces
  are `done`; every document has ≥1 derived memory, and total memory count
  (4,856) was stable for 90 s after all negative-zero-memory checks passed.
  Document status alone was not trusted (the earlier store confound); per-document
  `include=memories` was checked (`evaluation/results/sm_store_state.json`,
  `sm_snapshot.json`).
- No document was re-ingested where canonical content already matched. The
  final all20 Supermemory run used the actual local server binary at
  `localhost:6767`, read-only, with no paid search/extraction during the run.

### Protocol amendment

The unversioned judge alias `deepseek-v4.1-flash` began returning HTTP 400
BYOK errors from the provider after the arm-C development reader answers were
collected. Before either final 200-question run, both systems were switched to
the same pinned versioned judge `deepseek-v4.1-flash-1017` (same published
price table; the model named in the project environment). Reader, prompts,
questions, retrieval settings and accounting were unchanged. See
`evaluation/PROTOCOL.md`.

## 2. Architecture selection

Candidates were developed only on disjoint development partitions. The
strongest validated system remains **Genesis v7**:

1. Index each conversation turn as a document rendered
   `[date] speaker: text` with `text-embedding-3-small`.
2. Retrieve top-30 by pure dense cosine similarity (BM25 removed from ranking;
   hybrid had lower recall on multi-hop).
3. Render compact evidence lines only; no JSON metadata or scores.
4. Answer with the unchanged standard LoCoMo reader prompt and judge.

The final evaluation's arm-C (`genesis_facts`): D1 DeepSeek V4.1 Flash structured fact
extraction (max_tokens 2000, reasoning none, JSON array) was stable at parse
level (5/5; 25 facts; support/speaker 1.00 in diagnostics), and full
extraction artifacts were produced for conv-26 (1,707 facts), conv-30 (1,367),
and conv-41 (2,478); conv-42 was intentionally left partial after the dev
decision. End-to-end on conv-41 dev60, arm-C scored **35/60 (58.3%)** with
705 avg context tokens versus v7's **44/60 (73.3%)** at 1,635 tokens
(per-type arm-C: multi-hop 11/15, temporal 3/15, open-domain 4/8, single-hop
14/15, adversarial 3/7). Arm-C was rejected. Semantic extraction remains
unvalidated for end-to-end memory; the extraction-free v7 architecture is
frozen. (Arm-C was judged with the pinned 1017 judge; the v7 dev reference
was previously judged with the unversioned alias — the 9-question deficit is
much larger than a judge-format perturbation and arm-C's temporal collapse is
mechanistic.)

Rejected/retired on evidence: v8 reader prompt (dev 45/60), v9 coverage
retrieval (dev 46/60 at 2.5× context, not significant), v10 query-conditioned
compiler (offline gate failed), v11 sentence multi-vector (unconfirmed after
the earlier budget erratum), v12 rule-fact semantic memory (tied v7 14/30),
RAG (81/120 frozen six vs v7 86/120 at 5.4× context), local encoders
(unvalidated at reader level). Full details: `FINAL_ARCHITECTURE.md`,
`FINAL_ARCHITECTURE.md`, `FINAL_SCIENTIFIC_CLAIMS.md`.

### Checkpoint and harness repair

The checkpoint bottleneck was confirmed in `CheckpointManager.save()`:
serial repeated serialization of large checkpoints with duplicated primitive
arrays. Fixes in the MemoryBench checkout (`evaluation/memorybench_patch/`):
- SHA-1 dedupe of repeated primitive arrays (≥64 elements) with backward-
  compatible expansion on load and legacy pretty-JSON load: 869 MB → 9.5 MB
  (real smoke checkpoint 829 MB → 9.0 MB).
- Compact JSON serialization, atomic temporary-file + rename persistence.
- Save coalescing: at most one in-flight write plus one dirty follow-up per
  run; `flush()` awaits convergence and rethrows stored write errors.
- Verified round-trip, nested arrays, legacy load, leftover `.tmp` crash
  recovery, write-error propagation/recovery, and 100 rapid saves collapsing
  to 2 writes (`ALL CHECKPOINT TESTS PASS`). This preserved all completed
  results and made the 200-question runs practical (checkpoints 4.9–11 MB).

## 3. Prior validated evidence retained

- Frozen six-conversation partition (120 q): v7 **86/120 (71.7%)**,
  compact hybrid 80/120 (66.7%), RAG 81/120 (67.5%) at 8,727 context tokens;
  paired v7–hybrid 10–4 (p=0.180), v7–RAG 17–12 (p=0.458); conversation
  cluster bootstrap 95% CI [62.5%, 82.5%].
- Supermemory matched comparisons: dev/reserved 34/40 vs 36/40 (p=0.625);
  conv-41 dev60 44/60 vs 44/60 (p=1.0). Final all-ten result continues this
  picture: statistical parity with a small non-significant Supermemory edge.
- LongMemEval-S sealed partition **was not opened**: the independent protocol
  required a frozen candidate with a valid mechanism test and budget record;
  remaining budget is insufficient for a matched Supermemory ingestion, and
  the final sprint did not justify weakening the seal. No external paper
  submission was made.

## 4. Mathematics and proofs

The project's verified mathematical record is retained and compiled:
- `docs/proofs/VERIFIED_PROOFS.tex` / PDF, `docs/proofs/MATHEMATICAL_CONTRIBUTIONS.tex`,
  `docs/proofs/MEMORY_FORMATION_MATHEMATICS.tex`, `docs/proofs/EXTRACTION_UNCERTAINTY_MATH.tex`
  and `docs/proofs/COVERAGE_MATH.tex` with PDFs.
- Key corrected results: initial-state exhaustion uses `bᵀp₀` (not `Σb`);
  Fano bound `H(Y|M) ≤ Σ h(εᵢ)` and `I(X;M) ≥ H(Y) − Σ h(εᵢ)`; coding theorem
  requires fixed-length/uniquely decodable codes (one-shot non-prefix
  counterexample retained); bit complexity includes emission magnitudes;
  conditional-independence counterexamples and rectangular vs coupled
  robustness envelopes; extraction confidence is not completeness; selective
  recovery utility `Δ = πqu − c` and oracle-mapping caveats.
- Automated offline tests: **70 tests** including final artifact and budget
  checks; CI (`offline-ci`) runs unit tests, Python compilation, and the SDK
  example offline. No proof or claim of universal superiority is made.

## 5. Final cost and budget

All paid benchmark calls are in the experimental ledger
(`.genesis-cache/llm-cache/ledger.jsonl`; outside the repository).

| item | USD |
|---|---|
| Prior ledger | 8.4387 |
| Final evaluation spend | 10.3491 |
| — fact extraction + diagnostics (conv-26/30/41, partial conv-42) | 0.6448 |
| — Supermemory store ingestion/extraction (203 docs incl. repair) | 7.9272 |
| — arm-C dev60 (reader + pinned judge + embeddings) | 0.2121 |
| — final all20 Genesis v7 (reader/judge/embeddings) | 0.7761 |
| — final all20 Supermemory (reader/judge) | 0.7826 |
| — probes/rounding | 0.0063 |
| **Final raw ledger** | **18.7878** |
| historical unlogged adjustment | +0.1298 |
| **Reconciled total** | **18.9176** |
| absolute cumulative cap | 19.6995 |
| **remaining to absolute cap** | **0.7819** |
| conservative raw ledger guard | 19.44 |
| **remaining under raw guard** | **0.6522** |

Per-question query costs: Genesis v7 $0.00388/q (incl. reader $0.00075,
judge $0.00313, embedding $0.00000004); Supermemory $0.00391/q (reader
$0.00096, judge $0.00295; local embeddings free). Supermemory's extraction
dominance is clear: its measured store build cost is ~$7.93 for the new 203
documents vs effectively $0 extraction for Genesis (turn embedding cache).

## 6. Honest verdict and limitations

- **Competitive superiority: not achieved and not claimed.** Genesis v7 is a
  statistically indistinguishable alternative on accuracy at this sample size
  and uses ~39% fewer context tokens; Supermemory is nominally higher on these
  200 questions and is much cheaper to query (local bge embeddings, ~2× faster
  search) but pays a large LLM extraction bill at ingestion.
- Sample: 10 conversations, 200 questions, one reader and one pinned judge,
  one self-hosted Supermemory binary with our configured LLM extraction (not
  the hosted product). Question-cluster correlation is handled only at the
  conversation level with 10 clusters; intervals are wide.
- Arm-C and prior semantic arms failed or remained unconfirmed; structured
  extraction is not a validated advantage.
- LongMemEval-S is sealed and was not opened; no SOTA claim; no external
  submission.

## 7. Deliverables and reproduction

- `FINAL_ARCHITECTURE.md`, `FINAL_BENCHMARK_RESULTS.csv`,
  `SUPERMEMORY_COMPARISON.md`, `FINAL_COST_ANALYSIS.md`,
  `FINAL_SCIENTIFIC_CLAIMS.md`
- `genesis_research_paper.pdf` (LaTeX source `paper/genesis_research_paper.tex`)
- `genesis_final_review.zip` (also copied with the PDF to `~/Downloads`)
- Offline reproduction: `python3 -m unittest discover -s tests` and
  `python3 evaluation/reproduce_final.py` (reads archived
  `evaluation/results/final_inputs.json`; no network).
