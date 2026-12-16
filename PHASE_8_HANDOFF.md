# PHASE_8_HANDOFF — memory formation, Supermemory analysis, Genesis v6

> **Phase 11 note.** The Fano/chain display, the ``exact sufficient statistic''
> wording and the ``first quantified extraction-quality'' priority claim are
> superseded by `PHASE_11_ERRATA.md`; no priority is established.

Author: DeepSeek (takeover agent) · branch `deepseek-phase8` (from
`deepseek-phase7`) · 2026-12-15

## 0. Budget (hard cap $5)

| item | USD |
|---|---|
| Phase-7 end (ledger) | 3.9847 |
| logged Phase-8 calls (embeddings only, query embeds via proxy) | +0.0013 |
| **ledger now** | **3.9860** |
| unlogged MemoryBench answer+judge calls (see note) | ≈ +0.1298 |
| **reconciled estimate** | **≈ 4.1158** |
| remaining (reconciled) | ≈ **0.88** |

A hard spending guard was added to the local proxy (`phase7/sm_proxy.py`):
requests are refused (HTTP 429) when the ledger is within $0.02 of the cap.
**Accounting gap found and fixed:** MemoryBench's answer phase calls the
OpenAI *Responses* API (`/responses`); the proxy forwarded it but only
accounted `/chat/completions` and `/embeddings`, so the MemoryBench answer and
judge calls in Phase 7/8 were not written to the ledger. Estimated from the six
MemoryBench run reports' `tokens.totalTokens` ($0.225/M) plus ~700 tok/answer
judging ($0.30/M). Proxy patched to account `/responses` (input/output tokens).
No further paid calls made after this discovery. Services stopped at end
(Supermemory read-only server, proxy).

## 1. Supermemory memory database analysis (offline)

`SUPERMEMORY_MEMORY_ANALYSIS.md` (full numbers). Dump: `phase8/sm_memories.json`
(read-only via documented list API; no LLM calls). 70 docs → 258 chunks →
**1,221 memories** (mean 114 chars / 21.5 words; ~17.4 per document; 58% of source
chars). All have `documentDate`; 843 (69%) have `eventDate` (day). 82 memories
have version>1 (in-place updates); 6 static; no duplicates; **no
memory→source pointer** (metadata is temporal only; `/graph` 404 locally).
Preserved: 100% of numbers, all explicit ISO dates (6/6 parseable gold dates),
names for speakers. Lost/paraphrased: 62% of mid-sentence capitalised tokens,
discourse, provenance; gold-answer string appears in only 3/18 pilot memories
(but 18/18 correct after full extraction because search returns chunks too).
Versioning retains the latest ("As of …") and drops old values. Interpretation:
lossy paraphrase-with-dates, not faceted/graph memory.

## 2. Competitive failure analysis (memorybench LoCoMo 20 dev + 20 reserved)

`COMPETITIVE_FAILURE_ANALYSIS.md`. Dev 20: genesis 14/20 (0.70), rag 10/20
(0.50), genesis6 14/20 (0.70, 74% fewer tokens). Multi-hop 3/8 for all. Of the 5
multi-hop failures: 1 retrieval miss (gold session low-ranked), 3 evidence
present but wrong/incomplete answer, 1 enumeration/aggregation error; 4/5 had
the gold evidence session in the 30 turns the reader sees → **the bottleneck is
answer construction/aggregation, not retrieval.** Reserved fresh set (conv-30
q20–39): genesis 16/20 (0.80), genesis6 15/20 (0.75); multi-hop 2/6 both.
No statistical power at n=20; no leaderboard claim.

## 3. Genesis v6

`GENESIS_V6_ARCHITECTURE.md`. MemoryBench provider `genesis6` (archived in
`phase8/memorybench/genesis6_provider/`): same turn-level hybrid index as
`genesis`; adds **coverage-aware selection** (per-session cap 2 of primary
turns), **neighbour-turn expansion** around the top-6, **chronological order**,
**compact lossless rendering** (`[date] speaker: text`, drops score/metadata
JSON), provenance (sessionId, chunkIndex) recoverable. Outcomes: **74% fewer
context tokens at equal accuracy** (dev 6,366→1,632 at 14/20; reserved
6,421→1,640 at 15/20 vs 16/20). The token win is mostly the compact rendering
(ablation not run); **multi-hop accuracy unchanged** — the selection mechanism
did not address reader-side aggregation.

## 4. Mathematics

`MEMORY_FORMATION_MATHEMATICS.tex`: (A) universal lossless question compression
is impossible (injectivity ⇒ ≥ log|X| bits); (B) finite query family ⇒ answer vector (at most K bits) is task-sufficient;
the correct data-processing/Fano bound is I(X;M)≥H(Y)−Σh(ε_i) (Phase 11); (C) filter state (O(K) numbers) is sufficient for all
sign queries and future updates; per-query backward certificate suffix is
query-conditioned and non-composable (Phase-5 counterexample); union of
certificate suffixes over a query family is task-sufficient under positive
transitions (Phase 11); the 75–93% droppable-row figure is the measured
consolidation result, not a universal deletion theorem;
hierarchical levels L0–L4 as rate-distortion coarsenings (only L0 reversible);
recoverable compression with pointers; expected-usefulness = empirical risk
over a prior task distribution \hat P; interference R; the kept
counterexamples. The certificate helps *verified reconstruction* (droppable-row
certificates, provenance), not universal compression.

## 5. Novelty & prior-work review

`phase8/NOVELTY_REVIEW.md`: established (SDP, imprecise HMM backward, zonotope
AI, fixed-share, decision-theoretic memory value, cascaded retrieval,
LongMemEval, MemoryBench, Supermemory local) vs ours (exact single-edit
influence identity; certificate-validity characterisation for adaptive
transitions; sound approximations + rejected bound; empirical diagnostics and
negatives). No priority claim; no superiority claim.

## 6. Identity seed issue resolved two ways

- Original precommitted held-out: **blocked** — only `phase7/seed.sha256` was
  committed, no seed file exists; marked blocked (not fabricated).
- **New independent protocol** (`phase8/identity_v2.py`): fresh seed generated
  with `secrets`, hash precommitted first (`phase8/seed_v2.sha256`, commit
  `1296fb3`), seed revealed afterwards (`phase8/seed_v2.txt`), results in
  `phase8/identity_v2_{results.jsonl,summary.json}`. n=120 cases at n=6 (ring
  + block): matching resolves **78/120**, intervals **23/120**, both **0 wrong**;
  point 105/120; corrupt-domain control 68/120 wrong; fallback reads mean 0.89;
  scale n=8..64: box width 34.5→336.1, exact 11.6→158.5. Replicates the dev
  direction on fresh randomness.

## 7. Deliverables in this phase

- `PHASE_8_HANDOFF.md`, `SUPERMEMORY_MEMORY_ANALYSIS.md`,
  `COMPETITIVE_FAILURE_ANALYSIS.md`, `GENESIS_V6_ARCHITECTURE.md`,
  `MEMORY_FORMATION_MATHEMATICS.tex`, `phase8/NOVELTY_REVIEW.md`
- `phase8/sm_dump.py`, `phase8/sm_memories.json`, `phase8/identity_v2.py`,
  seeds/results, `phase8/ledger_phase8.json`
- `phase8/memorybench/{genesis6_provider, runs/mb-genesis6-20, runs/mb-res-genesis,
  runs/mb-res-genesis6}`
- MemoryBench repo updated (`src/providers/genesis6`, registration)
- `genesis_phase8_review.zip` (workspace archive incl. `../memorybench` sources)
- Tests: `python3 -B -m unittest discover -s tests` (20 OK)

## 8. Strongest defensible scientific contribution across all eight phases

1. **Mathematical (small, scoped):** the exact *single-edit influence identity*
   for the fixed-share filter (`s(e_j)=Σ_k c_{j,k} a_{j−1,k} e_{j,k}`, exactly
   linear per emission → O(K) exact edit-robustness certificate) and the
   *certificate-validity characterisation* for adaptive/edited transitions
   (nonnegative precomputable schedules preserve the exact backward certificate;
   causal-past evidence-dependent schedules break it — concrete counterexample;
   the per-query certificate is not composable, while the filter state is
   task-sufficient for all sign queries and future updates (minimality not
   claimed)). Accompanied by sound scalable
   bounds (interval, affine/zonotope), a rejected unsound bound, and negative
   results (minimality fails under the paired alphabet; full envelope is
   exponential). The core stopping rule itself is established (SDP / imprecise
   HMM backward inference); our contribution is its application and precise
   limits.
2. **Empirical (strongest new facts):** matched-condition public-benchmark
   evidence. (a) LongMemEval-S: turn-level retrieval matches full-context and
   hybrid accuracy at ~87% fewer reader tokens (dev/held-out/confirmatory
   sets), CoT-prompt hybrid reaches 95.0% (57/60) on a fresh confirmatory
   subset; (b) failure taxonomy showing retrieval saturates and errors are
   multi-answer-session aggregation / relative-date reasoning / abstention —
   reproduced in MemoryBench LoCoMo multi-hop (4/5 failures have the gold
   evidence in context); (c) a quantified extraction-quality analysis (no priority claim)
   of the self-hosted Supermemory memory store (1,221 memories): numbers/dates
   preserved, 38% proper-noun coverage, 3/18 literal gold-answer memories,
   no provenance pointers; (d) direct comparisons: 18-question LoCoMo temporal
   pilot — turn 18/18, fallback 18/18, Supermemory local (full extraction)
   18/18, hybrid 17/18; MemoryBench 20 q — genesis 14/20 vs rag 10/20; v6
   compact-context 74% token cut at equal accuracy; (e) negative: executable
   memory checks add nothing over a strong decision file; adaptive
   interaction bonuses, confidence-gated stopping, adaptive expansion, and
   certificate-gated stopping on LongMemEval do not help.
3. **No state-of-the-art claim.** We did not beat Supermemory (tie on the pilot;
   no hosted-platform comparison); we did not demonstrate an accuracy advantage
   over strong hybrid retrieval; our gains are token-efficiency and
   characterisation. The most useful path forward identified here: memory
   formation that produces aggregation-ready facts (or two-pass evidence
   extraction) rather than more retrieval.
