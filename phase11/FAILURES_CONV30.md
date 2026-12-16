# The two reserved multi-hop misses (conv-30 q4 and q11)

Development examples only.  Both systems miss both questions; nothing below is
used to tune Genesis v7, and the negative results register remains the source of
truth for what failed.

## q4 — "Which events has Jon participated in to promote his business venture?"

- Gold: **fair, networking events, dance competition**.
- Genesis v7: "A fair and networking event."  Supermemory: "Networking events
  and a fair."  Both judged incorrect.
- Gold evidence list: `D10:1` (fair), `D16:6` (networking), `D8:4`.
  `D8:4` is Gina talking about her own store, not Jon promoting his; the dance
  competition is `D8:13` ("I'm also hosting a dance competition next month to
  showcase local talent and ... bring more attention to my studio").  The
  annotated evidence list does not contain `D8:13`.
- Retrieval: Genesis's top 30 contains `fair` and `networking` but **no** dance
  competition turn.  Supermemory's top 30 does contain two dance-competition
  memories (indices 7 and 19), plus networking/fair results; its reader still
  omitted the dance competition.
- Reading: this is **not a clean architecture verdict**.  Genesis has a
  retrieval miss; Supermemory has the evidence but the reader did not include
  it (the memory says Jon is *hosting* a competition, which may or may not count
  as *participating*).  The evidence annotation is also inconsistent with the
  gold answer.

## q11 — "How long did it take for Jon to open his studio?"

- Gold: **six months**.
- Genesis and Supermemory both answer "About five months"; both judged
  incorrect.
- Evidence: `D1:2` (20 January 2023: Jon lost his job yesterday and will start
  a business) and `D15:13` (19 June 2023: grand opening tomorrow).
- Retrieval: Genesis's context contains June/July opening turns only (no
  January/February start); Supermemory contains a 1 February "still searching"
  memory and the June opening, but **not** the 20 January job-loss turn.
- Reading: both systems miss the start date, and the calendar interval
  20 Jan -> 20 Jun is five months, not six.  "Six months" may count inclusively
  or derive from a different anchor.  This is a **retrieval + label ambiguity**
  case, not evidence that either architecture can reason about the interval.

## Consequence

These two questions stay failures in every score.  They are examples of
retrieval recall, reader conservatism and annotation ambiguity; they are not a
reason to add a new architectural layer or to change the prompt.  The archived
`failure_analysis.json` records the keyword/item positions for audit.
