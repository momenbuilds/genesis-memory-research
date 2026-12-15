"""LongMemEval dev-subset validation: retrieval recall of the answer session.

For a small set of questions we chunk each haystack into sessions (truncated to
an embedding-friendly length), embed question + sessions with the Go embedding
endpoint, and measure whether the gold answer session is retrieved in the top-k
by cosine similarity. This validates the retrieval stage of Genesis v2 on real
benchmark data (not the free-text answer generation, which needs a text-model
scope decision). Uses the S (single-session) split.
"""
import json, subprocess, platform, os
from src.llm.client import embed

DATA = ("/Users/momen/Desktop/CODE/SaaS Development/research/memory/"
        "LongMemEval/data/longmemeval_s_cleaned.json")
MAX_CHARS = 3000


def session_text(turns):
    out = []
    for t in turns:
        out.append(f"{t['role'].upper()}: {t['content'][:MAX_CHARS]}")
    return "\n".join(out)


def recall_at_k(question, sessions, session_ids, ans_ids, ks=(1, 3, 5, 10)):
    texts = [question] + [session_text(s) for s in sessions]
    vecs, _ = embed(texts)
    q, mv = vecs[0], vecs[1:]

    def dot(a, b):
        return sum(x * y for x, y in zip(a, b))

    def norm(a):
        return sum(x * x for x in a) ** 0.5

    qn = norm(q)
    sims = [dot(q, v) / (qn * (norm(v) or 1)) for v in mv]
    ranked = sorted(range(len(sessions)), key=lambda i: -sims[i])
    ans_idx = [i for i, sid in enumerate(session_ids) if sid in ans_ids]
    gold = ans_idx[0] if ans_idx else None
    out = {}
    for k in ks:
        out[k] = int(gold in ranked[:k]) if gold is not None else None
    out['rank'] = (ranked.index(gold) + 1) if gold in ranked else None
    return out, ranked, sims


if __name__ == '__main__':
    data = json.load(open(DATA))
    n = int(os.environ.get('NQ', '6'))
    rows = []
    for q in data[:n]:
        res, ranked, sims = recall_at_k(q['question'], q['haystack_sessions'],
                                        q['haystack_session_ids'],
                                        set(q.get('answer_session_ids', [])))
        res.update(question_id=q['question_id'], qtype=q['question_type'],
                   n_sessions=len(q['haystack_sessions']))
        rows.append(res)
        print(json.dumps(res), flush=True)
    print("=== retrieval recall (n=%d questions) ===" % len(rows))
    for k in (1, 3, 5, 10):
        vals = [r[k] for r in rows if r[k] is not None]
        if vals:
            print(f"recall@{k}: {sum(vals)/len(vals):.2f}")
    ranks = [r['rank'] for r in rows if r['rank'] is not None]
    if ranks:
        import statistics
        print(f"median gold rank: {statistics.median(ranks)} / ~{rows[0]['n_sessions']}")
    with open('results/raw/lmeval_recall.jsonl', 'w') as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
