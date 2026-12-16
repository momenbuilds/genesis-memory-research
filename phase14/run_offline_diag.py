"""Offline coverage diagnostic for Phase 14 (free). Local bge-small encoder."""
import json, sys, time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'phase12')); sys.path.insert(0,str(Path(__file__).resolve().parent/'v10'))
from local_embedding import LocalEmbedder, MODELS, session_date
from memory_compiler import Turn, compile_query, item_coverage, evidence_full, classify, BM25, _budget
HERE=Path(__file__).resolve().parent
D=json.load(open(HERE/'data'/'locomo_dev48.json'))
P=json.load(open(HERE/'dev_protocol.json'))
emb=LocalEmbedder(MODELS['bge-small-en-v1.5'],pooling='mean')
QP='Represent this sentence for searching relevant passages: '
arms={a:{'cov':[],'ev':[],'chars':[],'ms':[],'full':0} for a in ['v7','k60','rrf','mmr','v10']}
for conv in D:
    sid=conv['sample_id']; c=conv['conversation']; turns=[]
    for s in range(1,60):
        for j,m in enumerate(c.get(f'session_{s}') or []):
            turns.append(Turn(f'{sid}:{s}:{j}',s,j,session_date(c,s),m.get('speaker',''),f"[{session_date(c,s)}] {m.get('speaker')}: {m.get('text','')}"))
    T=emb.embed([t.text for t in turns],prefix='')
    for q in conv['qa']:
        import re
        gold=set()
        for e in (q.get('evidence') or []):
            m=re.match(r'D(\d+):(\d+)',e)
            if m: gold.add((int(m.group(1)),int(m.group(2))-1))
        qv=emb.embed([q['question']],prefix=QP)[0]
        dense=[float(x) for x in (T@qv)]
        order=sorted(range(len(turns)),key=lambda i:-dense[i])
        def rec(name,sel,ms=0):
            arms[name]['cov'].append(item_coverage(sel,q.get('answer','')))
            arms[name]['ev'].append(1.0 if evidence_full(sel,gold) and gold else 0.0)
            arms[name]['chars'].append(sum(len(t.text) for t in sel)); arms[name]['ms'].append(ms)
        t0=time.perf_counter(); rec('v7',[turns[i] for i in order[:20]],(time.perf_counter()-t0)*1000)
        t0=time.perf_counter(); rec('k60',[turns[i] for i in order[:60]],(time.perf_counter()-t0)*1000)
        # RRF over fixed 2-way decomposition for all questions (baseline)
        parts=[p.strip(' ?.') for p in re.split(r'\band\b|;|,|\bboth\b',q['question']) if len(p)>3] or [q['question']]
        if len(parts)>1:
            bm=BM25([t.text for t in turns]); sc=[0.0]*len(turns)
            for sub in parts:
                sb=bm.scores(sub); qv2=emb.embed([sub],prefix=QP)[0]; sd=[float(x) for x in (T@qv2)]
                hy=[0.7*sd[i]+0.3*(sb[i]/max(sb) if max(sb) else 0) for i in range(len(turns))]
                for rank,i in enumerate(sorted(range(len(turns)),key=lambda j:-hy[j])): sc[i]+=1/(60+rank+1)
            sel=[turns[i] for i in sorted(range(len(turns)),key=lambda i:-sc[i])[:24]]
        else: sel=[turns[i] for i in order[:20]]
        rec('rrf',_budget(sel,12000))
        # MMR on top 60
        pool=[turns[i] for i in order[:60]]; sel=[]; chosen=set()
        for _ in range(20):
            best=None;bs=-1e9
            for i in order[:60]:
                if i in chosen: continue
                sim=float(T[i]@qv); red=max([float(T[i]@T[j]) for j in chosen],default=0)
                v=0.8*sim-0.2*red
                if v>bs: bs=v;best=i
            if best is None: break
            chosen.add(best); sel.append(turns[best])
        rec('mmr',sel)
        t0=time.perf_counter()
        r=compile_query(q['question'],turns,T,qv,embed_fn=lambda s: emb.embed([s],prefix=QP)[0])
        rec('v10',r.turns,(time.perf_counter()-t0)*1000)
out={}
for a,v in arms.items():
    out[a]={'n':len(v['cov']),'item_coverage':round(float(np.mean(v['cov'])),3),'full_evidence':round(float(np.mean(v['ev'])),3),'mean_chars':round(float(np.mean(v['chars'])),0),'mean_ms':round(float(np.mean(v['ms'])),2)}
    print(a,out[a])
json.dump(out,open(HERE/'results'/'offline_diag.json','w'),indent=1)
