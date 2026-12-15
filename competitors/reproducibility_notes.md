# Reproduction and proposed stress tests

No vendor service, key, payment, account or external upload was used. All retrievals were public pages and source files. No competitor was run end to end. Some offer free tiers or local configurations. Matching extraction, reading, judgment and hidden work was not established. Cost cannot be inferred from availability of open client code.

From the repository root run `python3 competitors/audit.py` to recount [published labels](vendor_labels.csv) offline. Add `--live` for a public HTTPS recheck using curl. The script compares ordered IDs, categories, outcomes and flags. A change in markup can cause a parser failure. [Source checksum and counts](vendor_recount.json) record the original HTML digest and derived tally. Source page text and questions are omitted. No statistical test was preregistered for the recount. It is a retrospective provenance check only.

For source verification run `python3 competitors/check_sources.py` with internet access. It compares pinned files with [SHA-256 digests](pinned.json). No downloaded code is executed. Products can diverge from upstream HEAD. Docs and prices are mutable.

## Tests applicable to every row

The [matrix](comparison_matrix.csv) prioritizes stressors for each comparator. Every failure below is hypothetical. No scaling curve, wall time, success rate or deletion guarantee has been inferred from a product feature.

| ID | Intervention | Observable failure |
|---|---|---|
| S | Increase distinct synthetic records from 1,000 to 10,000 to 100,000 to one million with fixed query distribution and answer density | Lower evidence recall at fixed budget, larger store or higher p95 search time |
| G | Vary event and ingest delays independently across 1, 30 and 365 days with persistent and expiring claims | Long-lived claims missed or expired claims presented as current |
| C | Switch a fact 1, 5 or 20 times and permute arrival order | More wrong current answers or loss of valid historical evidence |
| D | Introduce a false report, then copies of it versus independent reports. Correct it, then request removal of synthetic canaries | Incorrect confidence, stale answers, or residual retrieval by chunks, profile, graph, file or derivative. Audit soft deletion separately from source removal |
| L | Break an isolated coding exercise into 2, 10 or 50 sessions with resumptions and reverted decisions | Lower test pass rates or greater repeated work |
| F | Reverse half the task rules after common feedback, retaining untouched controls | Recovery takes more attempts, or controls regress |
| P | Repeat a failed plan with paraphrases and hold back unseen variants | Same failure repeated despite feedback or transfer below a no-memory policy |
| I | Hold corpus size fixed, replace unrelated items by plausible near matches | Wrong evidence displaces required evidence |
| T | Sweep 256, 1,024 and 4,096 reader tokens with complementary evidence under one fixed tokenizer | Lower joint recall or success at identical context size |
| R | Cap intermediate model calls and CPU time independently with all writes included | Latency, timeouts or task cost dominate apparent accuracy advantage |

Use isolated instances per world and arm. Commit a development split for adapter settings and freeze it before evaluation. Balance competing methods over common seeds and blind the scorer. Match reader, tokenizer, prompt envelope, access to event and ingest dates, output cap and tools. Count failed calls. Log writes, embeddings, summaries, feedback, background work, queue delay, raw and indexed storage where visible, retrieval latency, output tokens and total wall time. Measure both immediate and settled reads. Report unobservable quantities as unknown. A separate native arm uses each documented configuration. Suppress equal-compute conclusions if backend work is hidden.

For each separately authorized study, designate one primary metric and comparator before testing. Estimate paired world variance in a development pilot, choose a minimum meaningful difference, then freeze the number of worlds and resource limits. Bootstrap whole worlds and adjust confirmatory secondary tests together. Count unrelated negative transfer and abstentions. These planning notes do not constitute a completed or preregistered experiment. Million-record and paid tests remain unrun.

## Mapping to GENESIS's narrower replay question

[Protocol 02](../experiments/protocols/) asks how much of a history a **specified numerical reader** must revisit to recover its own decision. A graph system can answer a historical query using precomputed state, while an agent can answer it by reading notes. Neither necessarily implements the numerical reader. In the inspected materials no vendor commits to exact agreement with its own full-history model for every omitted prefix. This bounded observation about documentation does not rule out such a capability.

A meaningful comparison would separate three operating points. First, charge an online filter for maintaining sufficient state and report its zero historical reads at query time. Second, allow periodic checkpoints and include their space, invalidation and rebuild costs after corrections. Third, give every cold method only the append-only event stream, the same query and the same decision rule. Compare exact decision agreement and records read there. Evaluate product-level task success in a different table. A reduction in logical history records has no direct conversion into retrieved chunks, retrieval latency or prompt tokens.
