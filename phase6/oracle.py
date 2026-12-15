from phase6.common import p,run,full
def oracle(d):
    gold=[i for i,s in enumerate(d['haystack_session_ids']) if s in d['answer_session_ids']]
    pos=[(s,t) for s,h in enumerate(d['haystack_sessions']) for t,x in enumerate(h) if x.get('has_answer')]
    yield 'gold',*full(d,gold)
    turns=p.build_turns(d)
    yield 'marked',p.fmt_turns(turns,[i for i,x in enumerate(turns) if x[:2] in pos]),pos
    yield 'h10',*full(d,p.rank(p.hybrid(*p.session_scores(d)))[:10])
if __name__=='__main__':run('oracle',oracle)
