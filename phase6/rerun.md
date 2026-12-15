# Phase 6 reproduction

Work from the genesis root. Python standard library suffices except plots (Matplotlib 3.10.8). No new inference is needed to verify the distributed evidence.

~~~sh
python3 -B -m unittest discover -s tests
python3 -B -m reviews.phase6_verify > /tmp/genesis-phase6-audit.json
cmp reviews/phase6_math.json /tmp/genesis-phase6-audit.json
python3 -B -m phase6.check
python3 -B -m phase6.analyze --offline
python3 -B -m phase6.diagnose
python3 -B -m phase6.plots
~~~

[Public data](https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned/tree/98d7416c24c778c2fee6e6f3006e7a073259d48f) is external. Set LME to the local path of longmemeval_s_cleaned.json. Its SHA-256 is checked against the [Phase 5 pin](../results/statistics/lmeval_split_p5.json). Use a fresh copy if preserving output byte order. The following commands make no API requests.

~~~sh
python3 -B phase6/audit/prior.py "$LME" "$(mktemp -d)/audit"
python3 -B -m phase6.analyze
~~~

## Live rerun

A rerun can cost money. Requires EXPLABS_API_KEY, GENESIS_LLM_CACHE pointing to the project's existing private cache including its ledger, LME, same model access, and Git. Never use an unrelated key or a blank budget ledger for this project. Historical sources contain local default paths. Override them as above. Run a single process at a time. The original scripts stamp Git HEAD. For a ZIP copy initialize a local repository and commit the tree before rerunning. Work in a disposable copy and move the generated Phase 6 JSONL files out of that copy first, retaining both *_free_partial.jsonl files for route assignment. Existing output IDs are skipped, so an interrupted invocation can resume from cache. Never regenerate or edit split.json after inspecting the data.

~~~sh
python3 -m phase6.closed
python3 -m phase6.oracle
python3 -m phase6.baselines dev
python3 -m phase6.evaluate candidate
python3 -m phase6.operation
python3 -m phase6.recover
python3 -m phase6.check
python3 -m phase6.analyze
python3 -m phase6.plots
~~~

Raw rows store question ID, arm, selected session and turn indices, reader answer SHA-256, token usage, finish reason, coverage flags, judge label and revision. No chain-of-thought export. Exact response text, embeddings, public dataset and credentials stay outside the archive. A changed provider backend can change an answer or a judge label. The revision on a cached result identifies the runner, not creation of the underlying response. Phase 5 response reuse applies to identical calls only. Reconstruct the prompts using the frozen code. Common scoring sees labels only after generation. Oracle runs use a separate selector. The analysis uses observed per-arm reader token counts including cached equivalents, with shared index generation and judging reported separately. Prompt reproducibility does not guarantee backend determinism.

## Endpoint amendment

See [recovery](recovery.md). The command above reuses 32 complete free grids and generates 16 paid grids plus the paid short-label control. To regenerate the free test rows separately, invoke python3 -m phase6.frozen in another clean copy with no test.jsonl, retaining those 32 grids only. Never call the free runner on a partly paid grid. The paid runner checks a pessimistic cost against a $4.70 soft limit, leaving reserve. No ledger can audit unreported billing. Operation used the free route and short used the paid route, so changes between them cannot be attributed solely to formatting.
