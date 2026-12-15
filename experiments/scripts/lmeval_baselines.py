"""LongMemEval dev-subset: retrieval-recall comparison across baselines.

Methods compared (same documents = sessions, same question):
  BM25, dense (Qwen3 embedding), hybrid (0.5), fixed top-k (relevance-agnostic
  first-k), temporal (newest-first). Reports recall@{1,3,5,10} and median gold
  rank of the answer session. This isolates the retrieval axis; answer
  generation is a separate (scope-restricted) track.
"""
import json, os, statistics
from src.llm.retrieval import BM25, Dense, rank, hybrid, topk, temporal

DATA = ("/Users/momen/Desktop/CODE/SaaS Development/research/memory/"
        "LongMemEval/data/longmemeval_s_cleaned.json")
MAX_CHARS = 3000


def session_text(turns):
    return "\n".join(f"{t['role'].upper()}: {t['content'][:MAX_CHARS]}"
                     for t in turns)


def recall(ranked, gold, ks=(1, 3, 5, 10)):
    return {k: int(gold in ranked[:k]) for k in ks}, \
        (ranked.index(gold) + 1 if gold in ranked else None)


if __name__ == '__main__':
    data = json.load(open(DATA))
    n = int(os.environ.get('NQ', '10'))
    methods = {}
    agg = {m: {k: 0 for k in (1, 3, 5, 10)} for m in
           ('bm25', 'dense', 'hybrid', 'topk5', 'temporal')}
    ranks_agg = {m: [] for m in agg}
    n_ans = 0
    for q in data[:n]:
        sessions = [session_text(s) for s in q['haystack_sessions']]
        sids = q['haystack_session_ids']
        gold = [i for i, sid in enumerate(sids)
                if sid in set(q.get('answer_session_ids', []))]
        if not gold:
            continue
        gold = gold[0]
        n_ans += 1
        question = q['question']
        # dense (embed once for all queries of this question)
        dense = Dense(sessions)
        bm25 = BM25(sessions)
        dscores = dense.score(question)
        bscores = bm25.score(question)
        hscores = hybrid(bscores, dscores, 0.5)
        rankings = {
            'bm25': rank(bscores),
            'dense': rank(dscores),
            'hybrid': rank(hscores),
            'topk5': list(range(5)),
            'temporal': temporal(sessions, len(sessions)),
        }
        for m, r in rankings.items():
            rec, rk = recall(r, gold)
            for k, v in rec.items():
                agg[m][k] += v
            if rk is not None:
                ranks_agg[m].append(rk)
    print(f"=== retrieval recall (n={n_ans} questions with gold session) ===")
    header = f"{'method':10s}"
    for k in (1, 3, 5, 10):
        header += f"  r@{k}"
    header += "  med_rank"
    print(header)
    for m in agg:
        line = f"{m:10s}"
        for k in (1, 3, 5, 10):
            line += f"  {agg[m][k]/n_ans:.2f}"
        mr = statistics.median(ranks_agg[m]) if ranks_agg[m] else float('nan')
        line += f"  {mr:.1f}"
        print(line)
