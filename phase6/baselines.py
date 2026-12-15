from phase6.common import p,full,run

def clean(d):
    return dict(question=d['question'],haystack_dates=d['haystack_dates'],
                haystack_sessions=[[dict(role=t['role'],content=t['content']) for t in h] for h in d['haystack_sessions']])

def index(d):
    scores=p.hybrid(*p.session_scores(d))
    sr=p.rank(scores)
    tr,turns=p.turn_rank(d)
    return scores,sr,tr,turns

def render(turns,ids):
    ids=sorted(set(ids))
    return p.fmt_turns(turns,ids),[turns[i][:2] for i in ids]

def controls(d):
    d=clean(d)
    scores,sr,tr,turns=index(d)
    for n in (10,5,20):
        yield 'h'+str(n),*full(d,sr[:n])
    yield 'turn20',*render(turns,tr[:20])
    k=max(range(1,min(len(sr),20)),key=lambda i:scores[sr[i-1]]-scores[sr[i]])
    yield 'adaptive',*full(d,sr[:k])
    local=[i for i in tr if turns[i][0] in sr[:10]]
    yield 'hier20',*render(turns,local[:20])
    users=[i for i in local if turns[i][3]=='user']
    yield 'aggregate',*render(turns,users+local[:10])
if __name__=='__main__':
    import sys
    run(sys.argv[1],controls,6)
