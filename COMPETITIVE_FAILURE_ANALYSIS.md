# Competitive failure analysis — MemoryBench LoCoMo, multi-hop

Conditions: MemoryBench (MIT) LoCoMo benchmark, `searchLimit = 30` results
passed to the reader, provider answers built with the benchmark's own LoCoMo
prompt (Mem0-harness template), reader `deepseek-v4.1-flash-1214-uncensored`,
judge `deepseek-v4.1-flash`, embeddings `text-embedding-3-small`. Same reader /
judge / questions for every provider. 20 dev questions = conv-26 q0–q19
(`mb-genesis-20`, `mb-rag-20`, `mb-genesis6-20`).

## 1. Headline

| provider (dev 20 q) | correct | accuracy | temporal | open-domain | multi-hop | avg ctx tokens | MemScore |
|---|---|---|---|---|---|---|---|
| genesis (turn hybrid) | 14/20 | 0.70 | 9/10 | 2/2 | **3/8** | 6,366 | 70% / 2814ms / 6366 |
| rag (chunked hybrid) | 10/20 | 0.50 | 6/10 | 1/2 | **3/8** | 5,435 | 50% / 2935ms / 5435 |
| genesis6 (v6) | 14/20 | 0.70 | 9/10 | 2/2 | **3/8** | **1,632** | 70% / 6047ms / 1632 |

Reserved fresh set (conv-30 q20–q39, 20 questions never used before):
genesis **16/20 (0.80)** temporal 13/13, multi-hop 2/6 · genesis6 **15/20
(0.75)** temporal 12/13, multi-hop 2/6, ctx 6,421→1,640 tokens.

## 2. The five multi-hop failures (genesis, dev 20)

| qid | question | gold | answer | gold sessions | evidence in returned 30 | class |
|---|---|---|---|---|---|---|
| q7 | Caroline's relationship status? | Single | "Not specified in memories." | 2,3 | session_3 rank 5; session_2 absent | **retrieval miss** (partial evidence) |
| q11 | Where did Caroline move from 4 yrs ago? | Sweden | "Her home country." | 3,4 | both present (top-10 mrr 0.11) | **evidence present, answer wrong** (generic answer instead of the value) |
| q15 | What activities does Melanie partake in? | pottery, camping, painting, swimming | "Pottery, running, reading, violin, clarinet, painting." | 1,5,9 | all present (ranks 2,3,9) | **aggregation / enumeration error** (missing + extraneous items) |
| q18 | Where has Melanie camped? | beach, mountains, forest | "Not mentioned in memories." | 4,6,8 | all present in top ranks (2,5,6) | **reader/extraction failure** (evidence in context not found) |
| q19 | What do Melanie's kids like? | dinosaurs, nature | "Making things with clay." | 4,6 | both present | **reader/extraction failure** (wrong item) |

Classification (n=5): retrieval-miss 1 · entry presented-but-wrong-answer 3 ·
enumeration/aggregation 1. For 4/5 the gold evidence session is in the
returned 30 turns that the reader sees; **retrieval is not the main
bottleneck — answer construction is.** The retrieval metrics agree: multi-hop
hit@10 = 0.75 (genesis), 0.90 overall, and rag has higher retrieval MRR than
genesis on the same questions yet fewer correct answers.

## 3. Why regime-specific retrieval did not fix multi-hop

- **More/diversified context (v6: per-session cap 2, neighbour turns,
  chronological, compact)** changed nothing on multi-hop (3/8 dev, 2/6
  reserved) and left overall accuracy equal (dev 14/20) or −1 (reserved 15/20)
  while cutting reader tokens 74% (6,366→1,632 dev; 6,421→1,640 reserved) — the
  only measurable win.
- Chronological ordering lowers the reported hit@10 (0.50 for v6 multi-hop)
  because MemoryBench's hit@K is position-based; the reader still sees all 30.
- `rag` (chunked) has higher retrieval MRR (0.875 vs 0.546 genesis) but 50%
  accuracy vs 70%: retrieval metrics ≠ answer accuracy; turn-level granularity
  helped the reader more than chunk recall.

## 4. Diagnosis by stage (failure-stage attribution)

| stage | diagnosis |
|---|---|
| ingestion | session turns stored with date; fine |
| retrieval | adequate: gold session present in returned 30 for 4/5 failures; 1 miss from a low-ranked session |
| compression | memories single-event; enumeration requires union over many sessions — no aggregated "attribute" memory |
| reasoning | the reader (free DeepSeek, no reasoning) fails to union items across turns, misses the specific value in context, and answers "not mentioned" despite presence |
| answer generation | concise-answer constraint (Mem0 prompt: <5-6 words) + reader weakness likely contribute |
| evaluation | judge = LoCoMo ACCURACY_PROMPT; strict about named items; some wording may be harsh (e.g. "her home country") |

## 5. Implications for improvement (and what we did not get to test)

1. The next lever is **answer construction over evidence** (enumeration-aware
   extraction / aggregation), not retrieval. E.g. a two-pass reader: pass 1
   extract the relevant evidence items for the question, pass 2 assemble the
   set; or an LLM-condensed evidence list as context (query-time).
2. A stronger reader would likely move these failures more than any retrieval
   change; our budget did not allow a frontier-model comparison.
3. Agree with Phase 5/6: the bottlenecks are multi-answer-session aggregation,
   relative-date reasoning and abstention.
4. Not statistically powered: 20 dev / 20 reserved questions, single run,
   single judge; no leaderboard claim.

---

## Phase-9 correction (added after the turn-level diagnostic; supersedes §2 above)

§2's statement that "retrieval is not the main bottleneck" was based on
**session-level** presence of evidence. A turn-level check shows that the
answer-bearing *turns* were mostly **missing** from the 30 returned turns:

- Gold-turn recall in the returned 30 (genesis, 0.5/0.5 hybrid): only **5 of
  17 gold turns (29%)**; all gold turns present for just **1 of 8** multi-hop
  questions (conv-26 q3).
- Oracle: giving the reader **only the gold evidence turns** yields **8/8
  multi-hop (17/20 overall)** — the reader can answer when the right turns are
  shown.
- Retrieval probe (dev, conv-26, 419 turns): pure dense at turn level gives
  gold rec@30 **0.65** (multi-hop) vs **0.35** for the 0.5/0.5 hybrid;
  `text-embedding-3-large` pure dense has the best multi-hop MRR (0.47).

So the failure is **turn-level evidence recall** (BM25 on a question-only
query drowns semantic matches), not reader reasoning. Genesis v7 = compact
context + **dense-only** turn retrieval: dev 18/20 (multi-hop 7/8), reserved
18/20 (multi-hop 4/6, temporal 13/13) vs genesis 14/20 and 16/20.
