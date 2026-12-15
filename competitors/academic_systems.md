# Academic comparators and what a fair test would isolate

| Precedent | Mechanism present in primary source | Matched experiment |
|---|---|---|
| [MemGPT](https://arxiv.org/abs/2310.08560) | Tiered context managed through agent operations | Replay identical tasks with fixed tool policy and separately with autonomous memory calls. Count every intermediate request. |
| [A-Mem §§3.2–3.3, Appendix C](https://arxiv.org/html/2502.12110v1) | Note construction, similarity shortlist, model-selected links, evolution of related notes | Freeze the shortlist and compare links alone against links plus rewriting. Score previous states after corrections and charge write-time model calls. |
| [MemRL §§3–4](https://arxiv.org/html/2601.03192v1) | Intent, experience and explicit reward-updated utility. Similarity narrows candidates before value selection | Hold retrieval support fixed and compare similarity, observed reward and randomized paired inclusion. Compare recovery after a rule reversal. Reward for a selected set alone cannot identify the isolated contribution of each member. |
| [Zep §2](https://arxiv.org/html/2501.13956v1) | Fact validity and transaction timestamps | Cross delayed reporting with actual world changes. Ask what happened on D and what was known by D separately. |
| [Mem0 §3](https://arxiv.org/html/2504.19413v1) | Memory extraction, update choices and a graph extension | Compare the specific algorithm to current additive OSS writes with and without explicit corrections. Keep the extraction model fixed. |
| [SWE Context Bench v3 Tables 4–5](https://arxiv.org/html/2602.08316v3) | Prior trajectories and summaries under free or oracle selection | Use the oracle gap to diagnose missing evidence separately from the reader's ability to apply evidence. Repeat with equal numbers of context tokens. |

These are study designs derived from partial reading, with no claims to have run those implementations. Published results from different task sets and readers are excluded from local effect estimates. See [product audit](commercial_systems.md) for version differences.
