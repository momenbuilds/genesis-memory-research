# Phase 17 handoff

Read `PROJECT_STATE.md`, `PHASE_16_BENCHMARK_ERRATUM.md`,
`phase17/REAL_EXTRACTION_AUDIT.md`, `phase17/FACT_INDEX_ACTUAL.md`,
`phase17/V12_PILOT.md`, `phase17/EXTRACTION_UNCERTAINTY_MATH.tex`,
`phase17/CLAIMS_REGISTER.md`.

## Accounting

| item | USD |
|---|---|
| Phase-17 start | 7.5359 |
| Phase-17 spend | **0.9028** |
| — real extraction audit | 0.5588 |
| — batch extraction attempt | 0.3420 |
| — other (cached / free) | 0.0020 |
| ledger now | **8.4387** |
| historical adjustment | +0.1298 |
| reconciled | **8.5685** |
| Stage-B cap | 0.7500 (exceeded by 0.1528) |
| Phase-17 development ceiling | 2.5000 |
| absolute cap / guard | 19.6995 / 19.44 |
| reserved final | 5.0000 untouched |

The Stage-B overrun is recorded explicitly; no further paid work was done
after it.  Agent inference is separate.

## P0 corrections

`PHASE_16_BENCHMARK_ERRATUM.md`:
- sentence arm selected 300 words of sentences, then added parent turns without
  rechecking the budget (E: 342 vs 294 words).  Corrected evaluator
  `phase17/corrected_eval.py` enforces the budget after reconstruction; sentence
  support equals turn support in all eight modes.  The Phase-16 sentence gain is
  **withdrawn**; this is a lexical BM25 null, not a neural multi-vector claim.
- FactIndex was previously bypassed by a manual gold filter.  `phase17/factindex_eval.py`
  executes the API: 40/40 unique and 320/320 repeated oracle queries exact,
  320/320 provenance present.  This is an oracle consistency test, not
  end-to-end memory.
- Eight modes are one world, not independent observations.  Benchmark aliases
  are supplied, extraction was substring-scored, precommit seed text disagreed
  with the protocol, and latent counterfactuals are documented.

## Real extraction audit

100 precommitted LoCoMo turns (conv-26/30/41/42; hash a8892cc9...):
DeepSeek candidate vs Haiku reference: strict tuple precision 0.464, recall
0.394, unsupported-object rate 0, speaker accuracy 1.00, temporal agreement
0.846, negation 0.981, modality 1.00, duplicates 0.045.  Reference object
support 0.977; reference is LLM annotation, not human gold.  A batch extraction
of four conversations produced 224/260 unusable/truncated responses and 444
uselessly unnormalized facts.  Extraction is the current bottleneck.

## v12

`phase17/semantic_memory.py` implements raw + structured layers, uncertainty
signals and targeted source recovery.  Rule-fact pilot on 30 list questions:
v12 14/30 = v7 14/30 (no gain).  Controlled omission test: structured-only
coverage 0.364, recovery 0.750, but recovery uses oracle source mapping, so it
is a ceiling.  v12 is not promoted.

## Math

`EXTRACTION_UNCERTAINTY_MATH.tex`: confidence ≠ completeness; independent
omission bound; selective-recovery utility Δ=πqu−c; Clopper–Pearson audit
bound; counterexamples for confidence/polarity/pronoun recovery.  Existing
collision and dependence corrections retained.

## Status

v7 remains the validated default.  v11 is unconfirmed; v12 is not promoted.
Sealed LongMemEval-S was **not opened**.  Independent/competitive validation
remains reserved.

## Next

- Fix extraction: schema-constrained batching, predicate normalization,
  polarity checks, and a real parser for recovered source.
- Then run v12 against v7 at matched rendered-token budgets on a larger,
  precommitted list sample; calculate power before spending.
- Do not claim a semantic-memory win from oracle indices.
