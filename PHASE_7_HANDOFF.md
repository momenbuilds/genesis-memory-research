# PHASE_7_HANDOFF — finishing Codex's Phase-7 experiments; local Supermemory; MemoryBench

Author: DeepSeek (takeover agent) · 2026-12-15 · branch `deepseek-phase7`
(from `codex-phase7`; Codex's uncommitted `phase7/coding/` and `phase7/identity_dev.jsonl`
were preserved and committed here.)

---

## 0. Headline

1. **Frozen LoCoMo temporal pilot completed (18 questions, 3 conversations), no
   condition changed.** `turn` (turn-level hybrid top-20) and `fallback`
   (= conditional → turn20) both 18/18; `hybrid` and `aggregate` 17/18;
   `point` 15/18; `python` 14/18; **`conditional` (typed executable lookup)
   only 6/18** — the structured-execution arm did not help; 12/18 questions
   fell back.
2. **Supermemory self-hosted engine installed and run locally on this Intel Mac**
   (official binary v0.0.9 darwin-x64, sha256 verified; local bge embeddings; LLM
   via Experiential Labs through an accounting proxy; telemetry off; lite
   licence, 10k docs). On the same 18 frozen questions with the same reader
   prompt and judge, **after the background memory-agent extraction fully
   drained (75/75 agents): Supermemory 18/18, tie with turn 18/18 and fallback
   18/18** (hybrid/aggregate 17/18). An intermediate measurement taken while
   extraction was still running gave 12/18 — document status "done" does NOT
   mean the memory agent finished. (Self-hosted = user-supplied LLM, not the
   hosted platform's proprietary extraction.)
3. **Genesis integrated into official MemoryBench** (provider `genesis`, turn-level
   hybrid, same 0.5/0.5 fusion). Matched run (20 LoCoMo questions, same reader
   deepseek-v4.1-flash-1214-uncensored, same judge deepseek-v4.1-flash, same
   embeddings, k=10): **genesis 14/20 (0.70) vs built-in `rag` 10/20 (0.50)**;
   Hit@10 0.90 both; MemScore 70%/2814ms/6366tok vs 50%/2935ms/5435tok.
4. **Coding (executable-memory) study primary outcome FAILS**: `exec` and `file`
   are exactly identical (93.62% vs 93.62%; 0/0/32 worlds differ; attempts and
   `used` lists identical in all 1,536 paired tasks). Executable checks changed
   no choice while costing 12.5 probes and 12× rank time (286 µs vs 24 µs).
5. **Identity study**: dev (30 cases, n=4) — matching (conditional) resolves
   22/30 vs intervals 12/30, both zero wrong; point 26/30; corrupt-domain
   control wrong 16/30. **Held-out blocked**: only `seed.sha256` was committed;
   no `seed.txt` exists anywhere, so the pre-committed draw cannot be generated
   without invalidating the commitment.
6. Cumulative Experiential Labs spend: **$3.2286 of $5** (see §7).

## 1. Inherited state (audit)

- Branch `deepseek-phase7` created from `codex-phase7`; no Codex change deleted.
- Committed by Codex: `phase7/protocol.md`, `natural.md`, `identity_protocol.md`,
  `pilot.py` (index builder), `qa.py` (pilot arms), `identity.py`,
  `assignment.py`, `seed.sha256`.
- Untracked (preserved, now committed): `phase7/coding/` (PROTOCOL.md, study.py,
  results/raw.jsonl 12,288 rows, results/meta.json), `phase7/identity_dev.jsonl`.
- Already run by Codex before this takeover: 70 index files
  (`../.genesis-cache/p7_*.json`, 3 conversations × sessions), `p7usage.jsonl`
  (70 paid calls, $0.0323), coding study (12,288 rows), identity dev (30 cases).
- Not yet run: the 18-question QA pilot (`qa.py`) — done here; identity
  held-out — blocked (seed); Supermemory/MemoryBench — new work here.

## 2. Pilot QA (frozen protocol, unchanged)

Same reader `deepseek-v4.1-flash-1214-uncensored` (reasoning off, CoT prompt from
`natural.md`, 256 tokens), same binary judge (`Grade a temporal answer…`),
18 questions = first six cat-2 "When" questions per conversation.

| arm | correct | acc | mean prompt tok |
|---|---|---|---|
| hybrid (session hybrid top-10) | 17/18 | 0.944 | 6,627 |
| **turn (turn hybrid top-20)** | **18/18** | **1.000** | **893** |
| aggregate (speaking-pooled) | 17/18 | 0.944 | 4,008 |
| python (first-event direct) | 14/18 | 0.778 | 0 |
| point (planned first event) | 15/18 | 0.833 | 273 |
| conditional (strict singleton date) | 6/18 | 0.333 | 273 |
| **fallback (conditional else turn)** | **18/18** | **1.000** | 861 |

Fallback rate 12/18. Support recall: extract_hits 15/18, rank_hits 14/18.
The typed-execution arms (python/point/conditional) are not better;
`conditional` mostly returns `?` (strict single-date agreement across
alternatives fails), so `fallback` reduces to `turn`. Same conclusion as
Phase 5/6: turn-level retrieval is the strongest cheap arm; the structured
execution layer adds nothing here. (No claim beyond 3 clusters.)

## 3. Supermemory local engine — installed, run, compared

- Binary: official GitHub release `server-v0.0.9`, asset
  `supermemory-server-darwin-x64`; sha256 verified
  `c1e6f60d…3a3` (272 MB); runs as x86_64 Mach-O on this Intel Mac.
- Config: `SUPERMEMORY_DATA_DIR` outside repo; local embeddings
  `Xenova/bge-base-en-v1.5` (768d, 106 MB downloaded on first run);
  `OPENAI_BASE_URL=http://127.0.0.1:8799/v1` → local accounting proxy →
  `https://api.experientiallabs.ai/v1`; LLM model
  `deepseek-v4.1-flash-1214-uncensored` (the free `:free` variant hit its daily
  free limit); `SUPERMEMORY_DISABLE_TELEMETRY=1`, `SUPERMEMORY_NO_UPDATE_CHECK=1`,
  `SUPERMEMORY_NO_OPEN=1`. Lite licence: ≤10k docs (we used <100).
- `phase7/sm_proxy.py` forwards and logs every LLM/embedding call into the same
  ledger (Supermemory bypasses `src.llm.cache`), keeping budget accounting exact.
- Ingest: one document per LoCoMo session (session text with date), namespace
  per conversation, batch API; extraction via the memory agent (≈3–8 LLM calls
  per session); all 70 docs processed, 0 failed. ~$0.83 total including QA.
- Search: `POST /ns/{ns}/search {"query": question, "limit": 10}` returns mixed
  extracted `memory` + source `chunk` results; top-10 rendered as context and
  answered with the **same** reader prompt + judge as the pilot.

**Confound found and corrected.** `list/documents` shows status `done` as soon
as a document is ingested, while its background memory agent keeps running
(one memory agent per document, ~15–90 s, several LLM calls). An intermediate
Supermemory run (12/18, 1,916 reader tokens) was taken mid-extraction and is
kept in `phase7/sm_qa_partial/` for traceability. After all agents drained
(75 started, 75 completed, 0 failed; memory count 1,194) the arm was re-run on
the identical 18 questions (new prompt texts → new cache entries; ~$0.002):

| arm (same 18 questions) | correct | acc | mean reader pt |
|---|---|---|---|
| turn | 18/18 | 1.000 | 893 |
| fallback | 18/18 | 1.000 | 861 |
| **Supermemory self-hosted (full extraction)** | **18/18** | **1.000** | **843** |
| hybrid / aggregate | 17/18 | 0.944 | 6,627 / 4,008 |
| point | 15/18 | 0.833 | 273 |
| python | 14/18 | 0.778 | 0 |
| conditional | 6/18 | 0.333 | 273 |

Supermemory full-extraction: search latency mean 121 ms, context 3,353 chars
per question (extracted memories are compact), reader 843 tokens. So on the
frozen 18-question temporal pilot, turn-level hybrid, fallback, and the
self-hosted Supermemory engine are tied at 18/18; Supermemory uses slightly
fewer reader tokens because its extracted memories are shorter than 20 raw
turns. Caveats: self-hosted uses our LLM (not the platform's proprietary
extraction models); one reader prompt/judge; 3 clusters only; extraction cost
is substantial and background-asynchronous (must wait for memory agents).

## 4. Genesis in MemoryBench (official framework)

- Cloned `supermemoryai/memorybench` (MIT); `bun install` (360 packages).
- Added provider `genesis` (`src/providers/genesis/`): turn-level docs with
  dates, equal-weight 0.5/0.5 BM25+dense fusion (copy of `rag` search engine),
  embeddings `text-embedding-3-small` (Experiential Labs via `OPENAI_BASE_URL`);
  registered in `providers/index.ts`, `types/provider.ts`, `utils/config.ts`.
  Copy archived at `phase7/memorybench/genesis_provider/`.
- LLM routing: `@ai-sdk/openai` honors `OPENAI_BASE_URL`; pointed at the local
  proxy. Reader = `deepseek-v4.1-flash-1214-uncensored`, judge =
  `deepseek-v4.1-flash`, embeddings = `text-embedding-3-small` for both.

| MemoryBench, LoCoMo, 20 questions | correct | acc | MemScore | temporal | open-domain | multi-hop |
|---|---|---|---|---|---|---|
| **genesis** (ours) | 14/20 | **0.70** | 70% / 2814 ms / 6366 tok | 9/10 | 2/2 | 3/8 |
| rag (framework baseline) | 10/20 | 0.50 | 50% / 2935 ms / 5435 tok | 6/10 | 1/2 | 3/8 |

Hit@10 0.90 both; MRR 0.546 (genesis) vs 0.875 (rag) — chunked RAG finds the
marker chunk well but answers worse; turn-level context lets the reader
aggregate better. Same reader, judge, embeddings, question set, k=10.
Not run in MemoryBench: `-p supermemory` against the local server (would
re-extract a fresh container ≈ $0.1–0.6; budget decision — the direct local
comparison on the frozen pilot is reported above). The MemoryBench
`--preset published` numbers were not reproduced (different reader/judge).

## 5. Coding / executable-memory study (pre-registered primary outcome)

32 worlds × 8 methods × 48 tasks = 12,288 rows (seed 79017; wall 33.6 s).

| method | completion | init ok | mean submissions |
|---|---|---|---|
| **exec** | **93.62%** | 87.50% | 1.12 |
| **file** | **93.62%** | 87.50% | 1.12 |
| utility | 89.58% | 69.60% | 1.30 |
| no_revision | 87.89% | 76.17% | 1.24 |
| no_failures | 87.57% | 81.51% | 1.18 |
| bm25 | 75.39% | 61.98% | 1.38 |
| recent | 70.12% | 54.49% | 1.46 |
| empty | 50.39% | 24.35% | 1.76 |

Primary: exec − file = **+0.0000, 95% bootstrap [0.0000, 0.0000]** (wins/loss/tie
0/0/32); criterion (≥5 pp and lower > 0) **FAILS**. In all 1,536 paired tasks the
`attempts` and `used` lists are identical: the behavior probes never change a
choice because the revision-aware decision file already identifies the working
candidate. Exec pays 12.54 probes and 286 µs rank time vs 0 probes / 23.8 µs.
Delayed obsolete replays: 96 in both (its own failure-mode control).

## 6. Identity-uncertainty study

- Dev (30 cases, n=4): exact matching (conditional) resolves 22/30 vs interval
  12/30 (both zero wrong); point (singleton) correct 26/30; fallback reads
  mean 0.43 (max 4); corrupt-domain control wrong 16/30 (unsafe without the
  contract); mean worlds 3.5. Box width 12.5 → exact width 3.47.
- **Held-out blocked**: `identity.py` test mode reads `phase7/seed.txt` and
  checks its sha256 against the committed `phase7/seed.sha256`; no seed file
  exists in the workspace or cache. Generating a new seed would break the
  pre-committed randomness commitment, so the held-out conditions (n=6, 120
  cases, ring + block, 8/16/32/64 scale) were not run. Needs the seed from
  Codex's environment.

## 7. Budget (project cap $5; ledger is local accounting, not an invoice)

| point | cumulative USD |
|---|---|
| Codex Phase-6 end (reported) | 1.5326 |
| after Codex P7 index (70 calls, $0.032) | 1.5649 |
| after pilot QA (18 q, 7 arms) | 1.6227 |
| after Supermemory pilot comparison (partial-extraction 18 answers) | 2.4521 |
| after MemoryBench runs (genesis 20 + rag 20 + 1-q test) | 3.2286 |
| after Supermemory background memory agents drained + full-store re-run | **3.9847** |

Remaining ≈ **$1.02**. The background Supermemory memory agents spent ≈$1.3
after the first QA pass; this is part of the local-engine ingestion cost. All calls via Experiential Labs only. The free model's
daily quota was exhausted (documented); paid `deepseek-v4.1-flash-1214-uncensored`
($0.225/M in, $0.90/M out) used for Supermemory extraction and Phase-7 readers.
No additional provider, no credential in the repo (key read from env /
generated local Supermemory key from log, never written to git).

## 8. Supported vs unsupported

**Supported (this phase):** pilot arm accuracies and token counts; the
SuperMemory self-hosted installation + matched 18-question comparison (18/18
full-extraction, tie with turn; 12/18 mid-extraction documented as a
confound); MemoryBench genesis 14/20 vs rag 10/20 on 20 LoCoMo questions;
coding primary-outcome tie; identity dev numbers; budget ledger.
**Unsupported / blocked:** any claim about the hosted Supermemory platform or
`--preset published`; a held-out identity result (seed missing); statistical
significance from 3 conversation clusters (18 q) or 20 questions; "Genesis beats
Supermemory" in general (different settings, small n, self-hosted with our
LLM); a new general mechanism beyond the turn-level hybrid retrieval and the
certificate math of earlier phases.

## 9. Files / reproduce

- `phase7/sm_proxy.py`, `phase7/sm_compare.py`, `phase7/sm_qa_*.json` (18),
  `phase7/qa_*.json` (18), `phase7/summary.json`,
  `phase7/memorybench/{genesis_provider,runs/…}`.
- Commands: `python3 -B -m phase7.qa`; start Supermemory (`sm-bin`), proxy
  (`python3 -B -m phase7.sm_proxy`), `python3 -B -m phase7.sm_compare`;
  MemoryBench `bun run src/index.ts run -p genesis -b locomo -m … -j … -l 20 -r …`
  with `OPENAI_API_KEY`/`OPENAI_BASE_URL` pointed at Experiential Labs/proxy.
- Tests: `python3 -B -m unittest discover -s tests` (20 OK).
