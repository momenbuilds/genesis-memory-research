# Supermemory self-hosted: what its memory formation keeps and drops

Read-only analysis of the existing self-hosted Supermemory database
(`server-v0.0.9`, data in `../.genesis-cache/sm-data`, dumped via the documented
API to `phase8/sm_memories.json`). No LLM calls, no re-ingestion. Data: 3
LoCoMo conversations (70 sessions, 70 documents), local bge-base-en-v1.5
embeddings, LLM extraction = `deepseek-v4.1-flash-1214-uncensored` (paid) via
Experiential Labs. This is the **self-hosted** engine with our LLM, not the
hosted platform's proprietary extraction models.

## 1. What the store contains

| namespace | documents | chunks | memories |
|---|---|---|---|
| locomo0 (conv-26) | 19 | 82 | 366 |
| locomo1 (conv-30) | 19 | 60 | 300 |
| locomo2 (conv-41) | 32 | 116 | 555 |
| **total** | **70** | **258** | **1,221** |

Object shapes:
- **document**: id, title, type, summary (null), metadata.temporalContext
  {documentDate, eventDate}, system.status, timestamps.  `summary` is always
  null.
- **chunk**: id, position, content, documentId, metadata (source passages;
  mean 929 chars; the session text with headers).
- **memory**: id, `memory` (text), metadata.temporalContext{documentDate,
  eventDate[]} + temporalEventStartMs/EndMs, flags `isStatic`, `isInference`,
  `isLatest`, `isForgotten`, `version`, timestamps. **No source
  document/chunk id is stored in memory metadata** (only the temporal context)
  — provenance must be reconstructed by date/entity, and the local API has no
  memory→source edge (the documented `/graph` endpoint returns 404 locally).

## 2. Granularity and compression

- Memory text: mean **114 chars / 21.5 words** (median 113; max 261);
  80–160 chars is the modal bucket (925/1221). They are single atomic
  statements, e.g.
  *"On 2023-05-08, Melanie told Caroline she's got guts for embracing herself
  and continuing to pursue her goals."*
  *"Caroline says relaxing and expressing ourselves is key."*
- ~17.4 memories per document (15.8–19.3 across conversations).
- Character volume: source chunks 239,668 chars → memories 138,926 chars
  (**~58% of source chars; ~42% reduction**), ≈ 34.7k memory tokens vs ≈ 60k
  chunk tokens. This is a modest compression, not a large one: the engine keeps
  most content and adds its own attribution/date phrasing.
- No exact or normalised duplicate memory texts (0/1221); 10 memories share a
  first-50-char prefix (template-like paraphrases).

## 3. Temporal handling

- `documentDate`: 1,221/1,221. `eventDate`: **843/1,221 (69%)**; granularity is
  day (902 event dates; 6 other).
- Relative time is resolved against the session date and written into the text
  (`On 2023-05-08, …`, `As of 2023-10-13, …`).
- **Updates**: `version > 1` for **82 memories** (74 v2, 7 v3, 1 v4) — the
  engine rewrites/reconciles a memory in place and keeps the latest only
  (`isLatest` is true for all 1,221 returned; old versions are not returned by
  the list API). E.g. *"As of 2023-10-13, Caroline says she is ready to be a
  mom…"*. `isStatic`: 6 memories (stable facts such as *"Caroline's home
  country is Sweden."*). `isInference` false everywhere; `isForgotten` false
  everywhere in this snapshot.

## 4. What is preserved vs removed

Quantified against the source chunks (same 3 conversations):

- **Numbers/dates: fully preserved.** All 31 distinct 2–4 digit numbers in the
  source appear in memories (100%).
- **Proper-noun coverage: partial.** Distinct mid-sentence capitalised tokens:
  201 in source → 91 in memories, **77/201 covered (38%)**. Many uncovered
  tokens are discourse ("Hey", "Check", "Yay"), but concrete named things are
  also absent from memories (e.g. "Spain", "Bach", "Dash" in the source-only
  list) — those survive only in raw chunks.
- **Gold-answer presence for the 18 frozen temporal questions**: literal gold
  string in any memory text for **3/18** (memories paraphrase dates, e.g. ISO
  `on 2023-05-08`); for the 6 answers that are explicit ISO-parseable dates,
  **6/6** are present in memory text or `eventDate`. The remaining 12 are
  relative/partial dates ("the week before 9 June 2023", "June 2023") that need
  reasoning over `documentDate`.
- **Removed**: small talk, exclamations, repetitions, fine-grained turn
  structure, some entity names; hedging uncertain details into generic
  statements ("Caroline's home country is …"); the provenance edge.
- **Kept**: speaker attribution, event date, specific values/numbers, stable
  facts, and (via chunks, returned alongside memories by hybrid search) the
  original passages.

**Interpretation.** Memory formation here is *lossy paraphrase with dates*, not
faceted or graph-structured: no explicit relations/entities, no confidence, no
source pointer. Retrieval is hybrid over memories **and** chunks, so answers do
not depend on memory alone (consistent with 3/18 literal-answer memory coverage
yet 18/18 accuracy after full extraction: chunks carry much of the evidence).

## 5. Information needed per question type

- Single-fact recall: one memory is enough (values/dates well preserved).
- Temporal: `documentDate` + `eventDate` make explicit dates robust; relative
  answers still need arithmetic from the document date (memory text embeds the
  resolved date, which helps).
- Counting / aggregation / multi-hop: needs **many** memories across sessions;
  each memory is atomic single-event, so the reader must union them and the
  retriever must return the right set. This is where the MemoryBench multi-hop
  failures concentrate (§COMPETITIVE_FAILURE_ANALYSIS.md).
- Contradictions/updates: handled by versioning + "As of" phrasing; the old
  value is gone from the latest memory (may be a feature or a loss for queries
  about the past).

## 6. Limits

Single extraction pass, one LLM, 3 conversations (1,221 memories), one
snapshot; no comparison with the hosted proprietary extraction; entity
coverage measured with a crude capitalisation heuristic; no ground-truth
information-loss measure (only proxies and gold-answer presence).
