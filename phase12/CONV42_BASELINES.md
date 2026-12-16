# Matched conv-42 baselines (same 20 questions, reader, judge, prompt, limit 30)

Completed after Phase 11 left the independent split without a baseline.  All
three runs use the same 20 precommitted conv-42 questions, the same reader
(`deepseek-v4.1-flash-1214-uncensored`), judge (`deepseek-v4.1-flash`), and
LoCoMo prompt.  No Supermemory arm: its existing DB covers conv-26/30/41, not
conv-42, and re-ingestion is not affordable.

| arm | correct | acc | 95% Wilson | ctx tokens | search ms | temporal | multi-hop | open-domain |
|---|---|---|---|---|---|---|---|---|
| Genesis v7 dense | 14/20 | 0.70 | [0.48,0.86] | 1,504 | 1,069 | 10/11 | 3/5 | 1/4 |
| Genesis hybrid (compact) | 15/20 | 0.75 | [0.53,0.89] | 1,522 | 1,078 | 8/11 | 5/5 | 2/4 |
| Standard RAG | 15/20 | 0.75 | [0.53,0.89] | 8,309 | 1,792 | 11/11 | 3/5 | 1/4 |

Paired discordance (exact sign test):

- dense vs hybrid: 2 wins / 3 losses / 15 ties, p=1.00
- dense vs RAG: 1 win / 2 losses / 17 ties, p=1.00
- hybrid vs RAG: 3 wins / 3 losses / 14 ties, p=1.00

Misses: dense misses q1 (multi), q4 (open), q8 (temporal), q10 (multi),
q12 (open), q14 (open); hybrid misses q6/q8/q17 (temporal), q12/q14 (open);
RAG misses q1/q10 (multi), q4/q12/q14 (open).  Hybrid covers all five
multi-hop questions; RAG covers all eleven temporal questions; dense is
between them.

## Reading

- Conv-42 is harder for **every** arm (15/20 at best vs 18/20 on dev/reserved).
  The 70% is partly conversation/question mix, not only architecture.
- v7 is **not better than the strong baselines here**.  The dense-only change
  that helped dev multi-hop hurts conv-42 multi-hop (3/5 vs hybrid 5/5), while
  dense temporal is better than hybrid (10/11 vs 8/11).  With 20 questions the
  paired differences are not significant; the point estimates still contradict
  a claim that v7 generalises its 90% advantage.
- Compact hybrid matches RAG accuracy with ~5.5× fewer reader tokens
  (1,522 vs 8,309).  That is the strongest compact-context result on this split.
- Do not report a Genesis v7 win on conv-42.  The defensible claim is
  architecture-dependent trade-offs and conversation-level variance.

Raw: `phase12/conv42_baselines.json`; reports
`mb-p11-indep-conv42b`, `mb-p12-conv42-hybrid`, `mb-p12-conv42-rag`.
