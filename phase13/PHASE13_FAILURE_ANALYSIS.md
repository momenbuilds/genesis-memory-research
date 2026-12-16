# Phase 13 — failure analysis of the frozen six-conversation protocol

Diagnostic only.  The frozen partition (conv-43/44/47/48/49/50, 120 questions)
was not used to choose prompts, retrieval settings, or question subsets.
Source: `phase13/analysis/question_rows.json` (generated from existing run
reports by `phase13/failure_analysis.py`; no paid calls).

## Headline

| system | correct | accuracy | cluster-bootstrap 95% |
|---|---|---|---|
| Genesis v7 (dense turn retrieval, compact context) | 86/120 | 71.7% | [62.5%, 82.5%] |
| compact hybrid (`genesis_c`) | 80/120 | 66.7% | — |
| RAG (all six) | 81/120 | 67.5% | [59.0%, 75.2%] (Wilson) |

Per-conversation v7 accuracy ranges 55%–95% (SD 14 points); pooled
question-level Wilson intervals are narrower than the conversation-cluster
interval and understate generalisation uncertainty.

## Error taxonomy (v7, 34 errors)

| type | errors | accuracy |
|---|---|---|
| multi-hop | 16/51 | 69% |
| open-domain | 9/22 | 59% |
| temporal | 9/45 | 80% |
| single-hop | 0/2 | 100% |

RAG by type: multi-hop 33/51 (65%), open-domain 10/22 (45%), temporal
36/45 (80%).  RAG spends 8,727 context tokens and 2,316 ms of search per
question, against v7's 1,619 and 1,092.  Paired v7 vs RAG is 17-12 (sign
p=0.458): not significant, and the 5.4x context cost buys no gain.

Retrieval hit@k is 0.95 on correct answers and 0.79 on wrong ones, so pure
"nothing relevant retrieved" explains only a minority.

### 1. Incomplete enumeration is the largest single mechanism (12/34)

Every wrong list/count question had a retrieved context containing only a
strict subset of the gold items (mean 1.7 of 3.4 items).  Examples:

- "What items does John collect?" gold `sneakers, fantasy movie DVDs, jerseys`,
  context contains 2/3, answer gives 2.
- "Which geographical locations has Tim been to?" gold 3, context 1, answer 1.
- "How many roadtrips did Evan take in May 2023?" gold 2, answer 1.

The reader is faithful to the context; the retriever does not cover the
evidence set.  Hit@k is therefore the wrong metric for these questions; the
right one is gold-item coverage.  This motivates the coverage-oriented
selection rule in `COVERAGE_MATH.tex` and the genesis9 development arm.

### 2. Temporal granularity and anchoring (9 errors)

Misses are mostly one week/month early or late, not random:

- career-high month: gold June 2023, predicted July 2023;
- muffins: gold week of Apr 3–9, predicted week before Apr 16;
- hummingbird: gold first week of May, predicted late April;
- shop opening: gold May 1, predicted around May 9.

The memories carry absolute date prefixes, so this is a reader/date-arithmetic
failure on relative expressions, not a missing-retrieval failure (hit@k is 1
for most).  A date-normalisation prompt rule is tested on dev only.

### 3. Missing commonsense / named-entity resolution (8 errors)

- "board game where you find the imposter": gold `Mafia`, predicted `Among Us`
  (plausible but wrong title);
- "outdoor gear company likely signed John": gold `Under Armour`, answer refuses
  to name;
- "charity John might work with": gold `Good Sports`, answer gives a generic
  description.

The reader is over-conservative when the memory supports an inference but not
a literal string.  This is a calibration trade-off against abstention.

### 4. True retrieval misses (5 errors)

Five wrong answers have hit@k = 0 (sports besides basketball, Pixie's origin,
planned meeting places, favourite games, Connecticut residence).  These are
dense-retrieval vocabulary gaps, not context-length problems.

## What not to do

- Do not tune prompts or k on these six conversations and report the tuned
  score as generalisation.  Use conv-41 as the development set
  (`phase13/dev_protocol.json`, 60 precommitted questions) and keep the frozen
  six untouched for a single confirmation after development.
- Do not raise k globally: RAG already spends ~9,000 context tokens and is not
  more accurate; the failure is coverage, not volume.
