# PHASE_9_HANDOFF — compositional reasoning, final architecture, evidence package

Author: DeepSeek (takeover agent) · branch `deepseek-phase9` (from
`deepseek-phase8`) · 2026-12-15

## 0. Budget (absolute cap $5)

| item | USD |
|---|---|
| Phase-8 reconciled end | 4.1158 |
| Phase-9 logged calls (via proxy + direct explabs) | +0.2333 |
| **ledger now** | **4.2193** |
| historical unlogged MemoryBench estimate (fixed) | +0.1298 |
| **reconciled estimate** | **4.3491** |
| remaining | ≈ **0.65** |

No provider billing endpoint exists (probed 6 paths: all 404), so reconciliation
= ledger + documented estimate. `/responses` path now accounted by the proxy
(verified: judge/reader entries logged). Hard guards: proxy
`GENESIS_LEDGER_CAP=4.70`; direct scripts `BUDGET_USD=4.70`. Services stopped.

## 1. Missing formatting ablation → done (the token win is formatting)

MemoryBench LoCoMo dev 20, same hybrid ranking, same reader/judge:

| variant | accuracy | mean ctx tokens |
|---|---|---|
| genesis (hybrid ranking, JSON objects) | 14/20 = 0.70 | 6,366 |
| **genesis_c (same ranking, compact lines)** | 14/20 = 0.70 | **1,607** |
| genesis6 (v6 selection+compact) | 14/20 = 0.70 | 1,632 |

**−74.7% context tokens from compact rendering alone; v6 selection adds neither
accuracy nor tokens → retired.** (genesis_7 uses compact + dense-only.)

## 2. The real remaining problem diagnosed

- Oracle diagnostic (dev 20, diagnostics only): giving the reader **only the
  annotated evidence turns** gives **17/20 overall, 8/8 multi-hop** vs 13/20 and
  3/8 with the 30 retrieved turns. The reader *can* answer multi-hop.
- Turn-level check: the specific answer-bearing turns are mostly **absent** from
  the returned 30 turns — only **5/17 gold turns (29%)**; all gold turns present
  for 1/8 multi-hop questions. (This **corrects** the Phase-8 claim that
  retrieval was not the bottleneck; correction appended to
  COMPETITIVE_FAILURE_ANALYSIS.md.)
- Recall probe (dev, conv-26, 419 turns): the 0.5/0.5 BM25+dense ranking is
  the culprit — pure dense recall@30 is 0.65 multi-hop vs 0.35 hybrid (all-gold
  covered 4/8 vs 1/8); `text-embedding-3-large` pure dense has the best MRR (0.47).
- Reasoning mechanisms tested (dev 20, same context/reader): two-pass extraction
  **12/20**, evidence ledger **14/20**, ledger+deterministic union 14/19 — none
  beats full context (13/20 in the same harness); they add calls/tokens → not
  adopted.

## 3. Genesis v7 (dense-only turn retrieval + compact rendering)

| set | v7 | genesis (v5) | multi-hop v7 vs v5 | ctx tokens |
|---|---|---|---|---|
| dev 20 (conv-26 q0-19) | **18/20 = 0.90** | 14/20 = 0.70 | **7/8** vs 3/8 | 1,614 vs 6,366 |
| reserved 20 (conv-30 q20-39) | **18/20 = 0.90** | 16/20 = 0.80 | **4/6** vs 2/6 | 1,728 vs 6,421 |

Paired: dev 4 wins/0 losses (sign p=0.125); reserved 2/0 (p=0.50); pooled 6-0
(p=0.031; dev was used to select dense-only, so reserved is the independent
result — suggestive, not strong at n=20). Temporal unchanged (13/13 reserved;
9/10 dev). MemScore dev 90%/3990ms/1614tok; reserved 90%/3007ms/1728tok.
Dev v7 misses: conv-26-q5 (temporal), conv-26-q11 (multi-hop). Reserved misses:
conv-30-q4, conv-30-q11 (both multi-hop).

## 4. Final architecture (FINAL_ARCHITECTURE.md)

Turn index (`[date] speaker: text`, provenance sessionId+chunkIndex) → **pure
dense** turn retrieval top-k → **compact** context rendering → unchanged reader
prompt. Retired: certificate-gated stopping, adaptive/confidence expansion,
v6 selection/neighbours/chronological, ledger/two-pass layers, executable
lookups, interaction bonuses, executable-memory checks, BM25 in the turn ranker.

## 5. Mathematics

- `MATHEMATICAL_CONTRIBUTIONS.tex` — consolidated table with status
  (established / ours / negative / open), three-level explanations.
- `VERIFIED_PROOFS.tex` — proofs of all propositions + counterexamples.
- `MEMORY_FORMATION_MATHEMATICS.tex` (Phase 8) — impossibility, Fano bound,
  finite-family sufficiency, certificate union, hierarchy, recoverable
  compression, expected usefulness, interference.
- New in Phase 9: recall-probe findings support the "evidence-sufficiency"
  reading (task-aware sufficiency); no new theorem beyond Phase 8.

## 6. Deliverables (Phase 9)

`PHASE_9_HANDOFF.md`, `FINAL_ARCHITECTURE.md`, `MATHEMATICAL_CONTRIBUTIONS.tex`,
`VERIFIED_PROOFS.tex`, `MASTER_EXPERIMENT_RESULTS.csv` (77 rows),
`COMPETITIVE_COMPARISON.md`, `NOVELTY_REVIEW.md`, `NEGATIVE_RESULTS.md` (27
entries), `PAPER_OUTLINE.md`, `references.bib` (61 verified entries),
`REPRODUCE.md`, `phase9/ledger_phase9.json`, `phase9/reason_diag.{py,jsonl}`,
`phase9/recall_probe.py`, `phase9/make_master_csv.py`, `phase9/figures_phase9.py`
+ 4 PNGs, `phase9/memorybench/{genesis_c_provider,genesis7_provider,runs/…}`,
updated MemoryBench repo (genesis_c, genesis7 providers + registration),
correction appended to `COMPETITIVE_FAILURE_ANALYSIS.md`,
`genesis_phase9_review.zip`.

## 7. Honest status

- **Attributable improvement found (Phase 9):** dense-only turn retrieval
  (`genesis7`) raises multi-hop 3/8→7/8 dev, 2/6→4/6 reserved and overall
  0.70→0.90 dev / 0.80→0.90 reserved at ~75% fewer context tokens than the
  Phase-7/8 genesis; reserved-only paired result is 2-0 (p=0.50), pooled 6-0
  (p=0.031, dev-selected).
- **Mechanisms that failed:** evidence ledger, two-pass extraction, v6
  selection (no gain); certificate-gated stopping (no gain); executable memory,
  interaction bonuses (no gain).
- **Not achieved / not claimed:** SOTA; beating Supermemory (tie on 18-question
  pilot; self-hosted with our LLM); matched v7-vs-Supermemory on the 20+20
  questions (feasible with the existing DB, ≈$0.03, recommended next);
  end-to-end certificate→LLM guarantee; large-n statistical power.
