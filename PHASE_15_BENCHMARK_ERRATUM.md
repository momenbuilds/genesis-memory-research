# Erratum: Phase-15 synthetic benchmark is invalid for generalization claims

Status: **the 19/50 vs 18/50 synthetic result must not be interpreted as
evidence against Genesis v11.**  The original files are preserved byte-for-byte;
they are not silently replaced.

## Preserved artifacts and hashes

| file | SHA-256 |
|---|---|
| `phase15/make_synthetic.py` | `7911d6e8b5b1b83b166632dbf8de52cff44972f60e765a31cafa41d2ca3212e1` |
| `phase15/evaluate_synth.py` | `2e791bbd2d5ffc2ef898bcfefbce13859245727b48e040eb58a6f03ae4f3b7c1` |
| `phase15/data/synth_independent.json` | `51ac4feb4bc745b73a242b9184eb0b918bc6be000ca2be5aa4a8421084393c09` |
| `phase15/results/synth_eval.json` | `9668709b4c1c2af95e010e6292503d290696fb580768c94e4d490b67debc07db` |
| `phase15/PRECOMMIT.md` | `df0e381dc6a2a0fdd8dfe5e1789feb4027e644f5e1aab8266239e3939cf1b2fe` |

## Confirmed defects

1. **Speaker attribution.** `make_synthetic.py` line 19 assigns
   `p if len(turns)%2==0 else "Sam"`.  Half of the fact-bearing turns are
   spoken by Sam, while every expected answer attributes the facts to `p`.
   Example: `Sam: Last year I visited Perth and Oslo` is scored as an answer to
   "Which places has Ari visited?".
2. **No sentence-level decomposition.** All 40 initial fact-bearing turns
   (8 per persona, 5 personas) are single sentences.  The sentence index cannot
   isolate constituent facts that were never separated.
3. **Empty evidence annotations.** All 50 questions have `evidence: []`; there
   is no turn-level ground truth for retrieval scoring.
4. **Temporal mismatch.** The only period expression is "last year", while all
   generated sessions are dated March 2023; several gold values are not
   explicitly associated with the requested period.
5. **Fact concentration.** All answer-bearing facts occur in the first eight
   turns; the remaining 180+ turns are unrelated filler.
6. **Budget confound.** v7 retrieves 30 turns (2,311 mean characters in this
   run); v11 uses a 6,500-character budget (5,715 mean characters).  This is
   also not a token-matched comparison.
7. **Tiny discordance.** The 19/50 vs 18/50 difference contains only three
   discordant questions (2 v7-only, 1 v11-only), not a stable signal.

## Consequence

The experiment is a failed generator, not a test of multi-vector memory.  It
cannot establish that v11 fails to generalize, and it cannot establish that v11
works.  Phase-15 LoCoMo development numbers remain developmental only.

The claims register is amended: C15 changes from "rejected" to
"invalid/withdrawn".  The manuscript no longer treats the synthetic result as
reliable negative evidence.  A corrected world-state benchmark is built in
`phase16/` with executable queries, non-empty evidence and speaker-consistent
generation.

`phase16/world_benchmark.py` includes regression checks for speaker
attribution, answer executability and evidence presence.
