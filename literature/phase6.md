# Phase 6 | When do several records jointly answer a question?

**Finding.** Prior work already covers learned stopping after all predicted claims match, maintaining unresolved requirements with supporting passages, scoring sets directly, and computing exact aggregates from a source-linked event ledger. A defensible experiment must isolate a narrower claim. Can a fixed reader and budget exploit individually insufficient but jointly decisive evidence under updates, duplicates and missing facts? Merely finding one supporting session is inadequate for that test.

## Review scope

Five complete PDF files were obtained. I examined extracted full text selectively, including methods, evaluations, and the sections identified below. This is a partial review of each manuscript. Neither complete line-by-line verification nor independent reproduction was performed. Links identify the reviewed editions. All performance figures in this note are author-reported. Author-linked repositories are leads, with no claim that scripts, data licenses or results were independently verified. The original literature register predates this supplement.

### HALT

Daeyoung Roh and Donghee Han, [HALT, v3](https://arxiv.org/pdf/2608.02009v3), §§3–6, Limitations and Appendix A. [Code cited by paper](https://github.com/Noverse0/HALT).

A frozen search loop supplies new sentences. For each expected reasoning step a LoRA-trained Qwen2.5-3B verifier chooses among full, partial and absent support. The best label so far is retained. Requiring all claims to match is a direct precedent for conjunctive stopping. The verifier's HotpotQA training involved 9,626 pairs. Generated targets are separate from diagnostic targets built from annotated supporting facts. The latter are unavailable during normal search.

Table 1 reports 5.71 to 3.15 loops for gold targets on HotpotQA with a 3B host, while the exact-match interval for the change crosses the prespecified −2 percentage-point margin. Fewer loops do not establish equivalent accuracy. The gold MuSiQue analysis excludes 115 cases without atomic claims. Gold-trigger frequency on HotpotQA drops from 67.6% to 6.4% under a retrieval shift. Their §6.1 claim swaps are useful controls. A running maximum can preserve a match after its underlying fact has been corrected. Test revocation, failed decomposition and the cost of verification separately.

### Semantic Gain Graphs — withdrawn

Zeliang Li, Xiaofen Xing, Kailing Guo and Xiangmin Xu, [historical v1](https://arxiv.org/pdf/2610.15285v1), §§4–5. **The [current record](https://arxiv.org/abs/2610.15285) records withdrawal on 17 November 2026 and mentions inaccuracies in the discussion.** Exclude performance claims from competitive evidence.

The historical proposal scores how much one chunk adds given another. Cosine neighborhoods restrict candidate pairs. The model evaluates each neighborhood offline. The authors combine available directional scores into symmetric links and run Personalized PageRank seeded by query-relevant chunks. Their §4.1 explicitly distinguishes local ordered-pair judgment from utility conditioned on a whole set. Keeping candidate neighborhoods, propagation and filtering fixed while changing weights is a useful ablation idea. A pair score computed without knowing the query can miss a relation that matters for a specific question.

### ExecutionRAG

Jiaqi Wei, Wenxuan Huang, Chengdong Xu, Xiang Zhang and Wanli Ouyang, [Beyond Retrieval Failure, v1](https://arxiv.org/pdf/2610.21184v1), §§2–4, Appendices D–E. ArXiv version reviewed. Conference status was not independently checked.

Seed evidence grounds a register of requirements. Each has a note, attached passages and one of four states, pending, active, resolved or retired. Progress deltas guide search. Outside the model, evidence accumulates and retirement requires an explicit decision. Exhausted budgets permit partial answers. This directly anticipates a system with outstanding evidence requirements and links to their sources.

Against matched A-RAG, Table 9 reports a MuSiQue judge score increase from 44.9 to 50.2 with mean retrieved tokens rising from 5,015 to 7,161. In a different embedding configuration, Table 14 shows missing-evidence failures falling from 383 to 274, reasoning errors rising from 45 to 121, and total failures changing from 577 to 572. Avoid pooling these configurations. More evidence can move the bottleneck. One must distinguish availability, correct linkage, synthesis and appropriate abstention. A resolved status is still a fallible judgment.

### IRCoT

Harsh Trivedi, Niranjan Balasubramanian, Tushar Khot and Ashish Sabharwal, [Interleaving Retrieval with Chain-of-Thought Reasoning for Knowledge-Intensive Multi-Step Questions](https://aclanthology.org/2023.acl-long.557.pdf), ACL 2023, §§3–5, Limitations and Appendix F. [Code](https://github.com/stonybrooknlp/ircot).

The method alternates generating a reasoning sentence and searching with its help. A separate reader can then solve the question from the accumulated paragraphs. Figure 3 reports higher retrieval recall across tested combinations. Figure 4 explicitly flags the GPT-3 IIRC exception to the general answer improvement. Table 6 isolates use of a separate reader. The approach pays for repeated generation and needs space for demonstrations and evidence. The authors identify deprecation of their historical GPT-3 API model as a replication issue. For a fair comparison, cross retrieval policy with the same final reading prompt. Charge all intermediate calls and the final answer.

### MultiHop-RAG

Yixuan Tang and Yi Yang, [MultiHop-RAG, v1](https://arxiv.org/pdf/2401.15391v1), §§2–4, Limitations and Appendices A–B. [Repository](https://github.com/yixuantt/MultiHop-RAG).

The benchmark uses 609 news articles and 2,556 questions, including 301 null cases. Inference, comparison and temporal questions are generated from evidence with GPT-4 prompts. Required support is capped at four pieces. Section 2.3 excludes null cases from retrieval evaluation. Its Hit@K is the fraction of evidence recovered. First relevant rank and fractional coverage can both hide a missing necessary fact. Table 6 reports GPT-4 accuracy of 0.56 on retrieved chunks and 0.89 with reference chunks. The intervention changes both relevance and distractor composition. It does not isolate the causal effect of each chunk. The short answer format also leaves free-form explanation fidelity open.

## Stronger precedents beyond the five

A second search round used contrastive support, query–set scoring, provenance, aggregation, interaction attribution, and sufficiency judging. It found closer comparators. These references are a supplement, with targeted PDF checks for the first three and abstract screens for the others.

- **Executable aggregation.** Yang et al., [When Agent Memory Needs to Compute](https://arxiv.org/pdf/2610.19474), §§4–7, separate source-addressable trajectory spans from a reusable event ledger. TallyMem compiles step ranges, predicates and aggregate operators. A missing match ordinarily suppresses a subquery rather than supplying an unverified zero. Uncertain annotations preserve the underlying step. Its 776-question MINTEval test uses 99 held-out repositories and a commit-specific adaptation. A generic event ledger plus an executable query is already anticipated. Count ledger construction, compiler calls and the error rate of the proposed predicate. A deterministic sum over the wrong population is still wrong.
- **Contrastive sufficiency.** Trivedi et al., [DiRe](https://arxiv.org/pdf/2005.00789), §§3–4 and concluding caveats, probe disconnected reasoning by partitioning support and constructing contrasts with missing facts. The probe may penalize valid background knowledge. Synthetic fresh names and randomized values can reduce that ambiguity. Multiple annotated sources alone do not establish a genuine conjunction.
- **Gap-directed retrieval.** Li et al., [S2G-RAG](https://arxiv.org/pdf/2604.23783), §3.2 and Table 3, distill a judge for evidence sufficiency with missing-item records specifying category, target, slot and description. An empty predicted gap list is a learned judgment. For counting queries the judge may not even know that another event exists. A complete bounded enumeration or trusted index can give a stronger, conditional statement.
- **Evidence sets.** Song and Lee [score a complete candidate set against a query](https://arxiv.org/abs/2607.05712) using a learned energy function and generated contrasts. [HEAR-RAG](https://aclanthology.org/2026.emnlp-main.2210/) preserves higher-order facts alongside relations and source chunks. A generic set-scoring or hyperedge proposal needs a direct comparison.
- **Attribution.** Nematov et al. study [Shapley attribution for RAG](https://arxiv.org/abs/2507.04480). A source's average marginal contribution can conceal a specific partner necessary for success. Attribute joint effects separately and charge reader calls for all coalitions.
- **Provenance.** [Eywa](https://arxiv.org/abs/2605.30771) distinguishes archived evidence, validated facts and answer instructions. [Agent Zero Memory](https://arxiv.org/abs/2608.29606) combines timeline, graph and citation-linked documents. [LEDGER](https://arxiv.org/abs/2611.20927) uses explicit rules over sources, validity and deletion. Source links, revision and temporal validity are established design choices. A new contribution needs to show how those links change decisions after an edit or prevent duplicate counting.

## A discriminating experiment

Mark the following as design suggestions, without attributing any new result to this review.

1. Annotate alternative sufficient sets per query. If either record A alone or records B and C together suffice, credit A or the pair. Separate per-record recall, any complete valid set, and correctness with evidence. For null questions, score abstention independently. A finite list of annotated sets may miss valid alternative proofs.
2. For a fixed background of distractors evaluate neither item, only B, only C and both, replacing omitted items with length-matched irrelevant material. Keep order fixed within a block and randomize it across paired blocks. Define the interaction as both minus B only minus C only plus neither, using the same binary correctness measure. A response pattern 0,0,0,1 gives interaction +1. Positive interaction diagnoses complementarity for that reader. It does not establish logical necessity or faithful use of either source. Test that changing one operand flips the answer as predicted.
3. Separate conjunction from exhaustive aggregation. Two compatible dated records may establish a particular relation. A claim about **all** events needs a closed scope, an event identity rule, and a trace of every inclusion, exclusion and supersession. With an unexamined record that could increase a count, two indistinguishable observed histories allow different answers. No stopping rule consulting only those observations can guarantee that count. Under trusted bounds, test whether every possible unseen contribution still yields the same threshold decision.
4. Keep unchanged retrieval and reader controls, a gap-based controller, an executable scan of all eligible records, and an oracle of valid evidence as distinct arms. Use the same account-level split. Vary stale copies, conflicting events and irrelevant histories independently. Include the cost of corpus preparation and source verification. Reject claims of end-to-end advantage when only an oracle or additional inference produces the gain.

## PDF provenance

The five SHA-256 hashes below identify the actual downloads in the same order as the review. Complete PDF access was possible through the versioned v1 URL for the withdrawn paper. No manuscript is redistributed.

| Edition | Pages | SHA-256 |
|---|---:|---|
| HALT v3 | 23 | ae6987060c8b6a6e8e9a01a90c91a7f0e0dacf2ad57c338ba8106994a1e55c42 |
| Semantic Gain Graphs v1 withdrawn | 12 | 1bbcede0cafbe21df7244bdf1df9f65a66a2ac433b4146a1d80e9f789be2a6d8 |
| ExecutionRAG v1 | 17 | 2459ab0d3ea87e643d091c958224437bb068a948b547465f7de965d48dff4f2e |
| IRCoT ACL | 24 | d307211b02415e5a590e4a13165a2006ea53548d11566d33fd781ee1db80e3b6 |
| MultiHop-RAG v1 | 14 | 743155d9b0541c99a7f6fb89772fc0856cf32989db61204bb6796fe293cf0fcb |
