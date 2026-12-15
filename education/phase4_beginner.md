# Phase 4 for beginners

## What we tested
LongMemEval-S is a memory test for chat assistants: each question comes with a
long, dated chat history (about 50 sessions), and the assistant must find the
right information and answer. We compared several ways of choosing *which
history to show the answering model*:

- **full context** – show every session (about 105,000 tokens per question).
- **BM25** – keyword search to pick the 5 best-matching sessions.
- **dense** – embedding (meaning-based) similarity, top 5.
- **hybrid** – half keyword, half embedding; top 3/5/10.
- **temporal** – just the 5 newest sessions (usually useless).
- **genesis** – hybrid top-8, put in chronological order with dates.
- **adaptive** – start with 3 sessions; the model may say "INSUFFICIENT", then
  we show 8, then 16.
- **confidence_adaptive** – the model reports how sure it is (0–100); if low, we
  show more sessions.

## What we found (50 held-out questions, same reader and judge for every system)

| system | accuracy | avg tokens per question |
|---|---|---|
| hybrid_10 | 0.90 | 27,000 |
| hybrid_5 | 0.88 | 14,500 |
| genesis | 0.88 | 22,000 |
| full context | 0.82 | 105,000 |
| bm25_5 | 0.82 | 14,700 |
| adaptive | 0.82 | 18,500 |
| confidence_adaptive | 0.74 | 9,400 |
| temporal_5 | 0.26 | 11,100 |

Plain reading: **choosing good evidence beats dumping everything.** Hybrid top-10
got 90% while full context got 82% — with about 74% fewer tokens. Genesis did
well (88%) and matched the best hybrid retrieval, at 100% "gold evidence
retrieved". Adaptive versions did not help here because the free reader rarely
admits it is unsure and its self-confidence is poorly calibrated.

## What the "certificate" does and does not do
The certificate is a mathematically exact stopping rule for a *specific*
numerical voting rule: "if the remaining unread evidence cannot change the
sign of the vote, stop reading". It guarantees the **decision of that rule** is
unchanged — it does not promise the final free-text answer is correct. For
LongMemEval we therefore did not claim certificate coverage; we measured
retrieval and answer accuracy directly.

## The complexity correction in plain words
A single step of the filter has a special shape ("diagonal plus one rank-one
piece"), so it is cheap: O(K) work on a vector. But when you multiply many
steps together, the result is a full dense K×K matrix. So:
- rebuilding the state from the log is O(K·t);
- the segment tree's *query* (multiplying a matrix by a vector) is O(K² log t);
- but building the tree costs O(K³·t), and a single edit update costs
  O(K³ log t).
So the tree only pays off for long logs with many queries/edits. Earlier we
said O(K² log t) without saying "query only"; that was imprecise and is fixed.

## The adaptive transition result
If the probability of the world changing between two events depends on the time
gap (a Poisson model), the transition matrix changes at each step but stays
"nonnegative". The same backward stopping proof still works — so the exact
certificate survives time-aware and contradiction-aware dynamics.

## What we did not prove
No end-to-end guarantee from the certificate to a language model's answer. No
claim to beat Supermemory (their 94% used a much stronger paid reader, a
different judge, and different prompts). No Mem0/Supermemory direct run. No
experiential-learning evaluation yet.

## Cost
Everything here cost about **$0.21** (mostly embeddings $0.16 and judge
$0.04); the reader model was free. Identical requests are cached, so they are
never paid twice.
