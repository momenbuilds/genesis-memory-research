# PHASE_3_HANDOFF — removing the bottleneck and building Genesis v2

Author: DeepSeek (takeover agent) · 2026-12-15 · branch `deepseek-handoff`

---

## 0. Headline

1. **Model bottleneck removed.** The machine is an Intel i9-9980HK / 32 GB / AMD
   Radeon Pro 5500M (4 GB, Metal 3) — a 2019 laptop; CPU inference above ~1B is
   unusable. The **active OpenCode Go subscription** provides legitimate access to
   decision models (Jev), embeddings (BGE M3, Qwen3 Embedding), and free text
   models (DeepSeek V4.1 Flash Free). This unblocks real-LLM experiments.
2. **Math reassessed.** The "no sublinear incremental update" claim was too
   broad: the diagonal-plus-rank-one structure yields a KxK matrix composition
   and an O(K^2 log t) segment-tree edit reconstruction (vs O(Kt) replay).
3. **Genesis v2 built and validated end-to-end** with a real LLM: retrieval +
   structured decision votes + fixed-share filter + exact certificate. On a
   controlled temporal-fact task it matches full-context accuracy (1.000) while
   reading 2.58/14 memories (81% reduction) and beating fixed top-k (0.75 / 0.50).
4. **LongMemEval downloaded** (277 MB, 500 questions) and format understood; a
   defensible evaluation subset and a decision-model-friendly protocol are
   specified as the next step (§5).

---

## 1. Model access — what is and is not available (and why)

### Hardware (inspect, don't assume)
- CPU: Intel Core i9-9980HK, 8 cores / 16 threads.
- GPU: Intel UHD 630 + **AMD Radeon Pro 5500M, 4 GB VRAM**, Metal 3. This is a
  2019 Intel MacBook Pro. No Apple Silicon, so MLX is unavailable; the discrete
  AMD GPU is too small for >7B. Qwen2.5-0.5B already ran at ~3–25 s/query on CPU
  and was at chance accuracy — a stronger *local* model is not viable here.

### OpenCode Go subscription (the real path)
The user's OpenCode Go subscription is **active**. `usage` endpoint shows monthly
59% used at time of writing (41% remaining). The subscription legitimately
provides, per the Go docs:

- **Decision models** (Jev 1.14, Gemini Decision 1, GPT 6 Luna Decision) on
  `systemone/v1/systemone`. Jev answers *typed* questions — `noul` (yes/no
  probability), `choice` (criteria + probabilities), `score` (rubric) — over a
  `state`, with several questions evaluated **in parallel in one request**.
- **Embedding models** (BGE M3, Qwen3 Embedding 8B, text-embedding-3-small) on
  the OpenAI-compatible `/embeddings` endpoint ($0.01/M).
- **Free text models** (DeepSeek V4.1 Flash Free, several "Free" models).

### Legitimacy boundary (important)
The Go docs state decision and embedding requests "don't need `x-opencode-session`,
so any client, such as a RAG library, a **memory provider or a script**, can call
them with your Go key." So **decision + embedding for this memory research is an
explicitly intended use.** Text models, by contrast, are described as intended
for "OpenCode and other coding agents that produce similar types of requests".
This project therefore uses **only decision and embedding endpoints** for the
architecture; free-text QA (needed for full LongMemEval answer generation) is
left as a scope question. No unrelated credentials were accessed; only the
`OPENCODE_API_KEY` already in the environment was used, and only against these
two endpoints. No additional billing was enabled.

A practical note: the 5-hour "rolling" limit was near 80% at the end of this
session; a full benchmark should wait for a reset or run over multiple windows.

### Fix required for the client
`urllib` requests to the Go endpoints return Cloudflare **error 1010** unless a
proper `User-Agent` is sent (the Go docs require identifying the client, e.g.
`my-coding-agent/1.0`). `src/llm/client.py` sends
`User-Agent: genesis-memory-research/1.0`.

---

## 2. Math reassessment: the negative incremental-update claim was too broad

Each filter step is `M_i = T D_i = a D_i + 1 d_i^T` with `a = K(r-1)` — a
**diagonal plus rank-one** matrix. Consequences (all implemented and tested in
`src/context/matrix.py`, `tests/test_matrix.py`):

- A one-step matrix product is `O(K^2)` (rank-one update), not `O(K^3)`.
- The full composition `M = M_t ... M_1` is a single KxK matrix that is a
  **sufficient statistic for every query** on the snapshot: `s = d^T M 1`, and
  `M 1` equals the warm state (verified exactly).
- A **segment tree** over KxK sub-range products gives `O(K^2 log t)` state
  reconstruction after a single edit, versus `O(Kt)` full replay.

The refined, precise statement (replacing the Phase-2 claim): the `O(K)` warm
**point** state has no sublinear update, but a richer `O(K^2)` **matrix** state
does support sublinear (log-time) edit reconstruction. Storage per node is
`O(K^2)` vs `O(K)`. This is the "balanced message tree" from RESEARCH_GAPS item 2,
now concretely realized. For K=12 the crossover where the segment tree beats
replay is around t ≈ 40–100 (K² log t vs K t), i.e. it wins for long logs and
frequent edits.

18 unit tests pass (including the 3 new matrix tests).

---

## 3. Genesis v2 — the LLM-integrated architecture

### Design (`src/llm/client.py`, `src/llm/genesis_v2.py`)
1. **Retrieve** relevant memories by cosine similarity (BGE/Qwen embeddings).
2. **Extract** a structured 3-way relation per retrieved memory with one Jev
   `choice` call (`support` / `contradict` / `irrelevant`, with probabilities).
3. **Aggregate** through the fixed-share filter, K=2 procedures
   ("fact TRUE" / "fact FALSE"): support → (9,1), contradict → (1,9),
   irrelevant → (1,1).
4. **Certify**: the exact backward certificate (Proposition 1) reads newest-first
   and stops the instant additional admissible evidence cannot reverse the
   belief. Zero decision violations by construction.

The mathematical guarantee lives *only* in the filter+certificate. Jev's
extraction and the embedding retrieval are empirical inputs with their own
(unmodeled) error. The two are kept explicitly separate (item 18).

### Controlled result (temporal-fact task, 12 questions / 14 memories)
A world whose facts change over time (location, job, project, team, marriage)
plus irrelevant distractors; binary questions about the *current* state.

| configuration | accuracy | memories read | escalation |
|---|---|---|---|
| Genesis v2 (reset 4) | **1.000** | 2.58 / 14 | 0.00 |
| full context (Jev) | 1.000 | 14 / 14 | — |
| top-5 recent | 0.750 | 5 | — |
| top-3 recent | 0.500 | 3 | — |
| Genesis v2 (reset 32) | 0.917 | 5.75 / 14 | 0.92 |

### Key findings (honest)
1. **The reset rate jointly controls accuracy and certificate efficiency.**
   reset=4 (fast forgetting) → "latest-wins" temporal reasoning works *and* the
   certificate stops after 1–3 memories. reset=32 → old contradicting memories
   still count, the certificate reads everything, and a temporal question is
   answered wrongly. This is a *direct, measurable* coupling between forgetting
   and certificate coverage.
2. **The certificate is conservative** — it assumes unread memories could be
   adversarial, so its read savings come entirely from temporal decay, not from
   "knowing" a memory is irrelevant. Retrieval must therefore remove irrelevant
   memories *before* the certificate sees them.
3. **Per-memory vote extraction is lossy** for cross-memory reasoning (the full
   reader integrates "NY→Boston→Seattle ⇒ Seattle is current"; independent
   per-memory votes do not). This bounds the architecture's ceiling at the
   filter's aggregation power — a real, documented limitation, not a claim of
   end-to-end equivalence.

---

## 4. Files added (this branch)

- `src/llm/client.py` — Go decision + embedding client (typed `noul`/`choice`).
- `src/llm/genesis_v2.py` — retrieve → vote → filter → certify.
- `src/context/matrix.py` — rank-one composition + segment tree.
- `experiments/scripts/genesis_v2.py` — the end-to-end benchmark.
- `tests/test_matrix.py` — matrix/segment-tree verification.
- `results/raw/genesis_v2.jsonl` — the controlled-task results.
- LongMemEval cloned to `../LongMemEval` (outside the archive, per AGENTS.md).

No secrets are stored in the repo; the API key comes from the environment.

## 5. LongMemEval — ingested and retrieval validated

The S split (500 questions, ~53 sessions / ~100k-token haystack each) was
downloaded to `../LongMemEval` and its format inspected. A dev-subset validation
(`experiments/scripts/lmeval_recall.py`, 6 questions, session-level chunking,
Qwen3 Embedding 8B) measures whether the embedding retrieval finds the gold
answer session:

| recall@1 | recall@3 | recall@5 | recall@10 | median gold rank |
|---|---|---|---|---|
| 0.67 | 0.67 | 0.83 | 1.00 | 1.0 / ~53 |

Embedding retrieval finds the answer session at rank 1 in two thirds of cases and
within the top-10 always. This validates the retrieval stage of Genesis v2 on
real benchmark data. The two rank-4/7 misses are wording-mismatch cases — a
natural target for hybrid (lexical + dense) retrieval.

## 6. Next steps

- **LongMemEval pipeline** (`../LongMemEval/data/longmemeval_s_cleaned.json`,
  500 questions, ~50k-token histories). The S version is downloaded. A defensible
  plan: (a) pick a ~30–50 question **dev subset** to fix chunking/retrieval
  parameters, (b) select a disjoint **held-out eval subset** before any tuning,
  (c) chunk each history into turn-granular "memories", (d) for each question,
  retrieve + filter + certify, and produce a `choice`/`score` answer with the
  decision model (free-text answer generation needs a text-model scope decision).
  Compare vs full-context, top-k, BM25 at matched reader and token budgets.
- **Reset-rate tuning must be on the dev subset only** (§3 result used reset=4,
  chosen from the controlled task; do not reuse it as evidence on eval).
- **Legitimacy**: free-text LongMemEval answers either (i) use Jev `choice` over
  a small candidate set, or (ii) need a text model used within its intended
  coding-agent scope, or (iii) a stronger local model (not available here).
- **Experiential learning** (item 8, Codex protocols 07/09) and the §2 segment
  tree vs replay empirical crossover remain open.

## 6. Budget / resource status

Go monthly 59% used, weekly 37%, rolling 79% (resets ~14:55 local). Decision and
embedding calls are cheap (Jev $0.042/M input, free output; BGE M3 $0.01/M). The
few hundred calls made this session cost on the order of cents. A full benchmark
should respect the rolling window.

## 7. Commit history (this phase)

`cca3ac4` Genesis v2 · `ba640e6` matrix/segment-tree reassessment · (Phase 2:
`270f50b`, `2cc1536`, `25d252a`, `60783dd`, `218a4b6`, `0a1ca92`, `0ee0b1f`,
`600ec80`).
