from phase7.pilot import *
from src.llm.retrieval import BM25,hybrid,rank
from experiments.scripts.lmeval_p5 import cosine
from collections import Counter
def resolve(d,x):
    if re.fullmatch('[+-]?[0-9]{1,4}d',x):return (date.fromisoformat(d)+timedelta(days=int(x[:-1]))).isoformat()
    for fmt in ('%Y-%m-%d','%Y-%m','%Y'):
        try:datetime.strptime(x,fmt);return x
        except ValueError:pass
    return '?'
def execute(events,plan,strict):
    if not plan or any(type(j)!=int or not 0<=j<len(events) for j in plan):return '?'
    vals=[resolve(events[j][0],x) for j in plan for x in (events[j][1][3] or ['?'])]
    return vals[0] if not strict or len(set(vals))==1 else '?'
def enc(xs):
    return [v for j in range(0,len(xs),64) for v in api.embed(xs[j:j+64],E)]
def study(pair):
    i,d=pair
    records=[json.loads((W/f'p7_{i}_{s}.json').read_text()) for s,day,turns in raw(d)]
    turns=[(k,r['session'],r['day']+' '+text,text.split(':')[0]) for r in records for k,text in r['sources'].items()]
    events=[(r['day'],e) for r in records for e in r['events']]
    docs=[[r['day']+'\n'+'\n'.join(r['sources'].values()) for r in records],
          [t[2] for t in turns],[' '.join(e[1:3]) for day,e in events]]
    indexes=[(BM25(xs),enc(xs)) for xs in docs]
    meta=dict(conv=i,extraction=[r['usage'] for r in records],turns=len(turns),events=len(events),
              sources=len({e[0] for day,e in events}),documents=list(map(len,docs)))
    path=P/f'index{i}.json'
    if not path.exists():path.write_text(json.dumps(meta))
    qs=[(j,q) for j,q in enumerate(d['qa']) if q['category']==2 and q['question'].lower().startswith('when')][:6]
    for j,q in qs:
        path=P/f'qa_{i}_{j}.json'
        if path.exists():continue
        query=q['question']
        qv=enc([query])[0]
        sr,tr,er=[rank(hybrid(bm.score(query),cosine(qv,vec))) for bm,vec in indexes]
        ss={records[k]['session'] for k in sr[:10]}
        local=[k for k in tr if turns[k][1] in ss]
        speakers={t[3] for t in turns if t[3].lower() in query.lower()}
        agg=set(local[:10])|{k for k in local if len(speakers)!=1 or turns[k][3] in speakers}
        outputs={}
        def answer(name,ids,ctx):
            a,u=chat('Answer from dated dialogue. Extract relevant evidence and reason step by step, resolving relative dates against each chat date. End with FINAL: and a concise answer. If missing, say UNKNOWN.\n'+ctx+'\nQuestion: '+query,256)
            outputs[name]=(a.split('FINAL:')[-1].strip(),u,ids)
        answer('hybrid',[turns[k][0] for k in local],'\n'.join(docs[0][k] for k in sorted(sr[:10])))
        for arm,sel in [('turn',tr[:20]),('aggregate',agg)]:
            answer(arm,[turns[k][0] for k in sel],'\n'.join(turns[k][2] for k in sorted(sel)))
        subset=[events[k] for k in er[:20]]
        prompt='Compile WHEN. Choose rows describing the requested event, including conflicting accounts of that same event. Respond only with a JSON list of row numbers, best first, [] if unsupported.\n'+query+'\n'
        text,u=chat(prompt+'\n'.join(f'{k} {e[1]} {e[2]}' for k,(_,e) in enumerate(subset)),100)
        try:plan=json.loads(text)
        except Exception:plan=None
        if type(plan)!=list or len(plan)>20 or any(type(k)!=int or k<0 or k>=len(subset) for k in plan):plan=[]
        zero=dict(pt=0,ct=0,usd=0.)
        for arm,sel in [('python',[0] if subset else []),('point',plan),('conditional',plan)]:
            a=execute(subset,sel,arm=='conditional')
            outputs[arm]=(a,zero if arm=='python' else u,[subset[k][1][0] for k in (sel if arm=='conditional' else sel[:1])])
        fallback=outputs['conditional'][0]=='?'
        a,tu,ids=outputs['turn' if fallback else 'conditional']
        outputs['fallback']=(a,{k:u[k]+(tu[k] if fallback else 0) for k in ('pt','ct','usd')},ids)
        # Labels first enter here.
        evidence=set(q.get('evidence',[]))
        row=dict(conv=i,index=j,revision=rev,plan=plan,fallback=fallback,
                 support=len(evidence),extract_hits=len(evidence&{e[0] for _,e in events}),
                 rank_hits=len(evidence&{e[0] for _,e in subset}),arms={})
        for arm,(a,usage,ids) in outputs.items():
            if a in ('?','UNKNOWN',''):yes=False;judge=zero
            else:
                v,judge=chat('Grade a temporal answer. Accept equivalent dates or wording, reject unsupported precision, incorrect dates or missing answers. Respond YES or NO only.\n'+json.dumps([query,str(q['answer']),a]),8)
                assert v.upper().strip('.') in ('YES','NO')
                yes=v.upper().startswith('YES')
            row['arms'][arm]=dict(ok=int(yes),usage=usage,judge=judge,ids=ids,hits=len(evidence&set(ids)),digest=hashlib.sha256(a.encode()).hexdigest())
        with path.open('x') as f:json.dump(row,f)
if __name__=='__main__':
    rev=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    pool(study,list(enumerate(data())))
