"""Retrieval-only probe: gold-turn recall on dev multi-hop (conv-26) across
embedding models / hybrid weights / granularity. No reader calls."""
import json, re, math
from collections import defaultdict
from src.llm import explabs
from src.llm.retrieval import BM25, rank, hybrid

ROOT="/Users/momen/Desktop/CODE/SaaS Development/research/memory"
data=json.load(open(f"{ROOT}/memorybench/data/benchmarks/locomo/locomo10.json"))
item=[x for x in data if x['sample_id']=='conv-26'][0]
conv=item['conversation']
def sdate(n):
    m=re.search(r'(\d+)\s+(\w+),?\s*(\d{4})', conv.get(f'session_{n}_date_time',''))
    if not m: return ''
    months=['january','february','march','april','may','june','july','august','september','october','november','december']
    mm=next((i+1 for i,x in enumerate(months) if x.startswith(m.group(2).lower())),1)
    return f"{m.group(3)}-{mm:02d}-{int(m.group(1)):02d}"
turns=[]
for s in range(1,40):
    msgs=conv.get(f'session_{s}')
    if not msgs: continue
    for j,x in enumerate(msgs):
        turns.append(dict(s=s,j=j,dia=x.get('dia_id'),text=x.get('text',''),speaker=x.get('speaker',''),date=sdate(s),key=(s,j)))
print("turns:", len(turns))
dev=item['qa'][:20]
def gold_turns(qa):
    out=[]
    for e in (qa.get('evidence') or []):
        m=re.match(r'D(\d+):(\d+)', e)
        if m: out.append((int(m.group(1)), int(m.group(2))-1))
    return out
def cos(a,b): return sum(x*y for x,y in zip(a,b))
def nrm(a): return math.sqrt(sum(x*x for x in a)) or 1
def eval_ranks(ranks, qs):
    # ranks: list of ranked turn-indices; qs: list of gold-turn key lists
    rec={k:[0,0] for k in (5,10,20,30,60,100)}; mrr=[]; allcov=0
    key_to_i={t['key']:i for i,t in enumerate(turns)}
    for rk, gold in zip(ranks, qs):
        gold=[g for g in gold if g in key_to_i]
        if not gold: continue
        gset={key_to_i[g] for g in gold}
        for k in rec:
            rec[k][0]+=len(gset & set(rk[:k])); rec[k][1]+=len(gset)
        first=next((i+1 for i,x in enumerate(rk) if x in gset), None)
        if first: mrr.append(1/first)
        allcov += int(gset <= set(rk[:30]))
    n=len(qs)
    return {k:round(v[0]/max(1,v[1]),2) for k,v in rec.items()}, round(sum(mrr)/max(1,len(mrr)),3), allcov, n
# gold turns for all dev questions (and multi-hop subset)
qs_all=[gold_turns(q) for q in dev]; qs_mh=[gold_turns(q) for q in dev if q.get('category')==1]
mh_idx=[i for i,q in enumerate(dev) if q.get('category')==1]
texts=[f"[{t['date']}] {t['speaker']}: {t['text']}" for t in turns]
bm=BM25(texts)
bs=bm.score(dev and dev[0]['question'])  # per-question below
def rank_for(question, dscores, w=0.5):
    b=BM25(texts).score(question)
    return rank(hybrid(b, dscores, w))
for model in ('text-embedding-3-small','text-embedding-3-large'):
    vecs=explabs.embed(texts, model)
    print(f"\n=== {model} ===")
    for w in (0.0, 0.3, 0.5, 0.7, 1.0):  # 0=pure bm25? note hybrid(bs,ds,w): w*bs+(1-w)*ds
        ranks_all=[]; ranks_mh=[]
        for i,q in enumerate(dev):
            qv=explabs.embed([q['question']], model)[0]
            dsc=[cos(qv,v)/(nrm(qv)*nrm(v)) for v in vecs]
            rk=rank_for(q['question'], dsc, w)
            ranks_all.append(rk)
            if i in mh_idx: ranks_mh.append(rk)
        ra=eval_ranks(ranks_all, qs_all); rm=eval_ranks(ranks_mh, qs_mh)
        print(f" w={w}: all rec@10/30={ra[0][10]}/{ra[0][30]} mrr={ra[1]} allcov30={ra[2]}/{ra[3]} | multi-hop rec@10/30={rm[0][10]}/{rm[0][30]} mrr={rm[1]} allcov30={rm[2]}/{rm[3]}")
