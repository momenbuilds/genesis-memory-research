# Competitive comparison — all measured results, with conditions

Two tables, never mixed: (A) **independently reproduced** under matched
conditions by us; (B) **published / vendor-reported** numbers (not comparable).

## A. Independently reproduced (matched reader, judge, embeddings, questions)

### A1. MemoryBench LoCoMo (official framework), same reader/judge for every row

Reader `deepseek-v4.1-flash-1214-uncensored`, judge `deepseek-v4.1-flash`,
embeddings `text-embedding-3-small`, LoCoMo prompt, `searchLimit=30`.

| set | provider | correct | acc | temporal | multi-hop | ctx tokens | MemScore |
|---|---|---|---|---|---|---|---|
| dev 20 (conv-26 q0-19) | rag (framework chunked) | 10/20 | 0.50 | 6/10 | 3/8 | 5,435 | 50%/2935ms/5435 |
| dev 20 | genesis (hybrid+JSON) | 14/20 | 0.70 | 9/10 | 3/8 | 6,366 | 70%/2814ms/6366 |
| dev 20 | genesis_c (hybrid+compact) | 14/20 | 0.70 | 9/10 | 3/8 | 1,607 | 70%/2208ms/1607 |
| dev 20 | genesis6 (selection+compact) | 14/20 | 0.70 | 9/10 | 3/8 | 1,632 | 70%/6047ms/1632 |
| dev 20 | **genesis7 (dense+compact)** | **18/20** | **0.90** | 9/10 | **7/8** | 1,614 | 90%/3990ms/1614 |
| reserved 20 (conv-30 q20-39) | genesis | 16/20 | 0.80 | 13/13 | 2/6 | 6,421 | 80%/4057ms/6421 |
| reserved 20 | genesis6 | 15/20 | 0.75 | 12/13 | 2/6 | 1,640 | 75%/2371ms/1640 |
| reserved 20 | **genesis7** | **18/20** | **0.90** | 13/13 | **4/6** | 1,728 | 90%/3007ms/1728 |
| dev 20 | supermemory (self-hosted, existing DB) | 16/20 | 0.80 | 8/10 | 6/8 | 2,446 | 80%/145ms/2446 |
| reserved 20 | **supermemory (self-hosted, existing DB)** | **18/20** | **0.90** | 13/13 | 4/6 | 3,089 | 90%/70ms/3089 |
| independent conv-42 20 (q0-19) | genesis7 (precommitted) | 14/20 | 0.70 | 10/11 | 3/5 | 1,504 | 70%/1069ms/1504 |
| independent conv-42 20 | genesis_c hybrid | 15/20 | 0.75 | 8/11 | 5/5 | 1,522 | 75%/1078ms/1522 |
| independent conv-42 20 | rag | 15/20 | 0.75 | 11/11 | 3/5 | 8,309 | 75%/1792ms/8309 |

**Matched 40-question comparison (Phase 10).** Same reader, judge, prompts,
`searchLimit=30`, and questions; Supermemory is the actual Phase-7 self-hosted
v0.0.9 store read through the existing database (no re-ingestion; document
counts unchanged). Paired: dev Genesis 3 wins/1 loss (sign p=0.625), reserved
0/0 (p=1.000; both answer the same 18/20, missing the same two multi-hop
questions), pooled 3-1 (p=0.625). **No statistically detectable difference.**
Genesis uses 34–44% fewer reader tokens; Supermemory's search is 21–43× faster
because its embeddings run locally. This is the matched comparison that was
open in Phase 9.

**Independent conversation-level split (Phase 11).** A precommitted 20-question
sample from conv-42 (untouched by Phases 7/9/10) gives Genesis v7 14/20 (0.70;
95% Wilson [0.48,0.86]), open-domain 1/4, multi-hop 3/5, temporal 10/11.  The
point estimate is below dev/reserved 18/20, but the difference is not
significant at n=20 (Fisher p=0.235; vs pooled 36/40 p=0.070).  Matched
baselines on the same 20 questions score 15/20: compact hybrid (1,522 tokens,
multi-hop 5/5) and standard RAG (8,309 tokens, temporal 11/11); paired
differences vs v7 are p=1.0.  Treat 90% as **conversation-dependent**; v7 has
no measured advantage on conv-42 and the compact hybrid is the stronger compact
arm there.

### A2. LoCoMo temporal pilot (18 "when" questions, 3 conversations, frozen)

Reader `deepseek-v4.1-flash-1214-uncensored` (CoT prompt), binary judge same
model family, all phases identical question set.

| arm | correct | acc | mean reader tok |
|---|---|---|---|
| turn hybrid top-20 | 18/18 | 1.000 | 893 |
| fallback (conditional→turn) | 18/18 | 1.000 | 861 |
| **Supermemory Local (self-hosted, full extraction)** | **18/18** | **1.000** | 843 |
| hybrid (session top-10) | 17/18 | 0.944 | 6,627 |
| aggregate | 17/18 | 0.944 | 4,008 |
| point | 15/18 | 0.833 | 273 |
| python | 14/18 | 0.778 | 0 |
| conditional (typed execution) | 6/18 | 0.333 | 273 |

Note: Supermemory self-hosted with our LLM tied the best arms (18/18) after the
memory agents finished draining; an intermediate run (mid-extraction) gave
12/18 — documented in PHASE_7_HANDOFF.

### A3. LongMemEval-S (500 questions; ours: dev 30, heldout 50, confirmatory 60/48)

Reader `deepseek-v4.1-flash-1214-uncensored`, judge `deepseek-v4.1-flash`,
`text-embedding-3-small`, 10–12 systems, official prompt templates.
Key points: held-out 50: hybrid_10 0.90, hybrid_5/genesis 0.88, full 0.82;
confirmatory 60: hybrid_10_cot **0.950** (57/60) vs hybrid_10 0.867 (sign
p=0.125); turn-level top-20 matched hybrid at ~87% fewer reader tokens; Phase 6
48-question sample: turn 40/48, hybrid 10 40/48, aggregate 41/48, genesis v4 39/48.

### A4. Supermemory self-hosted memory store (no re-ingestion; read-only dump)

1,221 memories from 70 sessions: mean 114 chars; 58% of source chars; 100% of
numbers; 38% of mid-sentence proper nouns; 69% have eventDate; 82 versioned
updates; no memory→source pointer; gold-answer string in 3/18 pilot memories.

### A5. Coding agent study (scripted, 32 worlds × 48 tasks)

exec = file = 93.62% (tie, criterion fail); utility 89.6%, no_revision 87.9%,
no_failures 87.6%, bm25 75.4%, recent 70.1%, empty 50.4%.

### A6. Identity uncertainty (fresh independent replication, n=120)

matching resolves 78/120 vs intervals 23/120; zero wrong; point 105/120.

## B. Published / vendor-reported (not comparable — different reader, judge, prompts, subset)

| source | setting | reported |
|---|---|---|
| Supermemory (Nov 2026 run card) | LongMemEval-S, Claude Sonnet 5.5 reader, gpt-4o judge, hybrid top-30 | 94.0% accuracy, 5,012 avg input tokens/question, 488 ms median search |
| LongMemEval (Wu et al. ICLR 2025) | benchmark definition, 500 questions, 5 abilities | benchmark |
| Mem0 / Zep / LangMem / Memobase / MemOS | LoCoMo prompt reused by MemoryBench | prompt source |

**We do not claim to beat Supermemory or to be state of the art.** Direct
self-hosted comparisons: tie on the 18-question temporal pilot; and on the
matched 40-question MemoryBench set (20 dev + 20 reserved) there is no
statistically detectable difference (Genesis 36/40 vs Supermemory 34/40;
pooled discordant 3-1, sign p=0.625; reserved exactly 18/18 both). Genesis uses
34–44% fewer reader tokens; Supermemory's search is much faster. The earlier
20+20 v7-vs-rag comparison is a different provider (framework RAG baseline), not
Supermemory.
