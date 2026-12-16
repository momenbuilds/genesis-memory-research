"""Controlled representation-granularity experiments (offline, cached embeddings)."""
import json, sys, time, re
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.llm import cache
from src.llm.explabs import embed
from phase15.common import load_convs, turns_for, sentences, clauses
from phase15.metrics import coverage, evidence_recall, evidence_precision
HERE=Path(__file__).resolve().parent
BUDGET=6500
EVENT_CUE=re.compile(r"\b(went|go|going|started|start|bought|adopt|adopted|moved|visited|attended|joined|made|planned|met|won|lost|broke|fixed|celebrated|traveled|trip|camped|hiked|graduated|married|born|died)\b",re.I)
Q="Represent this sentence for searching relevant passages: "

def rvec(t):
    v=cache.get("embed:text-embedding-3-small",t)
    if v is None: raise RuntimeError("missing remote vector: "+t[:40])
    return np.asarray(v,dtype=np.float32)

def build(conv):
    ts=turns_for(conv)
    for t in ts: t["v"]=rvec(t["render"])
    units={"sentence":[],"clause":[],"event":[]}
    for t in ts:
        for s in sentences(t):
            txt=f"[{t['date']}] {t['speaker']}: {s}"
            units["sentence"].append({"text":txt,"turn":t["id"],"v":rvec(txt)})
        for s in clauses(t):
            txt=f"[{t['date']}] {t['speaker']}: {s}"
            u={"text":txt,"turn":t["id"],"v":rvec(txt)}
            units["clause"].append(u)
            if EVENT_CUE.search(s): units["event"].append(dict(u))
    return ts,units

def select_units(units, qv, budget=BUDGET, limit=None):
    if not units: return []
    M=np.stack([u["v"] for u in units]); sc=M@qv
    order=np.argsort(-sc)
    out=[]; used=0
    for i in order:
        u=units[int(i)]
        if used+len(u["text"])>budget: continue
        out.append(u); used+=len(u["text"])
        if limit and len(out)>=limit: break
    return out

def select_turns(ts,qv,k=30,budget=None):
    M=np.stack([t["v"] for t in ts]); sc=M@qv
    order=np.argsort(-sc); out=[];used=0
    for i in order:
        t=ts[int(i)]
        if budget and used+len(t["render"])>budget: continue
        out.append(t); used+=len(t["render"])
        if len(out)>=k: break
    return out

def multivec(ts,units,qv,k=30):
    by={}
    for u in units:
        by.setdefault(u["turn"],[]).append(float(np.dot(u["v"],qv)))
    scores={tid:max(v) for tid,v in by.items()}
    order=sorted(scores,key=lambda x:-scores[x])[:k]
    m={t["id"]:t for t in ts}
    return [m[i] for i in order if i in m]

def multivec_full(ts,units,qv,budget=BUDGET):
    by={}
    for u in units:
        by.setdefault(u["turn"],[]).append(float(np.dot(u["v"],qv)))
    scores={tid:max(v) for tid,v in by.items()}
    order=sorted(scores,key=lambda x:-scores[x])
    m={t["id"]:t for t in ts}; out=[];used=0
    for tid in order:
        t=m.get(tid)
        if not t: continue
        if used+len(t["render"])>budget: continue
        out.append(t); used+=len(t["render"])
    return out

def mixed(ts,units,qv,k=30):
    by={}
    for u in units:
        s=float(np.dot(u["v"],qv)); cur=by.get(u["turn"])
        if cur is None or s>cur[0]: by[u["turn"]]=(s,u)
    order=sorted(by,key=lambda x:-by[x][0])[:k]
    m={t["id"]:t for t in ts}; out=[]
    for tid in order:
        s,u=by[tid]
        t=m[tid]
        # keep the derived unit only when it beats the full turn and is short
        if float(np.dot(t["v"],qv)) < s and len(u["text"]) < len(t["render"]):
            out.append({"id":tid,"render":u["text"],"derived":True,"v":u["v"]})
        else:
            out.append({"id":tid,"render":t["render"],"derived":False,"v":t["v"]})
    return out

def exhaustive(ts,units,q,ent,qv,budget=BUDGET):
    terms={w for w in re.findall(r"[a-z0-9]+",q.lower()) if len(w)>2}
    cand=[]
    for u in units:
        tw={w for w in re.findall(r"[a-z0-9]+",u["text"].lower())}
        hit=len(terms&tw)
        if hit or any(x in u["text"].lower() for x in ent):
            cand.append((hit+0.01*float(np.dot(u["v"],qv)),u))
    cand.sort(key=lambda x:-x[0]); out=[];used=0
    for s,u in cand:
        if used+len(u["text"])>budget: continue
        out.append(u); used+=len(u["text"])
    return out

def evalset(selected, q):
    ctx="\n".join(x.get("render") or x.get("text") for x in selected)
    ids=[x["id"] if "id" in x else x["turn"] for x in selected]
    gold=set()
    for e in (q.get("evidence") or []):
        m=re.match(r"D(\d+):(\d+)",e)
        if m: gold.add((int(m.group(1)),int(m.group(2))-1))
    c=coverage(q.get("answer",""),ctx)
    return {"literal":c["literal"],"semantic":c["semantic"],"ev_recall":evidence_recall(ids,gold),
            "ev_precision":evidence_precision(ids,gold),"chars":len(ctx),"n_units":len(selected)}

def main():
    convs=load_convs(); rows=[]
    for conv in convs:
        ts,units=build(conv)
        qs=conv["qa"]
        qtexts=[q["question"] for q in qs]
        embed(qtexts)
        Qm=np.stack([rvec(q) for q in qtexts])
        for q,qv in zip(qs,Qm):
            ent=[t["speaker"] for t in ts[:1]]
            ent=[w for w in re.findall(r"\b[A-Z][a-z]+\b",q["question"])]
            arms={}
            arms["v7_turn_top30"]=select_turns(ts,qv,30)
            arms["turn_top20"]=select_turns(ts,qv,20)
            arms["sentence"]=select_units(units["sentence"],qv)
            arms["clause"]=select_units(units["clause"],qv)
            arms["event"]=select_units(units["event"],qv)
            arms["multi_vector"]=multivec(ts,units["sentence"],qv)
            arms["multi_vector_full"]=multivec_full(ts,units["sentence"],qv)
            arms["mixed"]=mixed(ts,units["sentence"],qv)
            arms["exhaustive_scan"]=exhaustive(ts,units["clause"],q["question"],ent,qv) if re.match(r"^(what|which|how many)",q["question"].lower()) else select_turns(ts,qv,30)
            for a,sel in arms.items():
                r=evalset(sel,q); r.update({"arm":a,"q":q["question"],"answer":q.get("answer"),
                    "category":q.get("category"),"n_candidates":len(units["clause"])})
                rows.append(r)
    json.dump(rows,open(HERE/"results"/"granularity_rows.json","w"),indent=1)
    agg={}
    for a in sorted(set(r["arm"] for r in rows)):
        sub=[r for r in rows if r["arm"]==a]
        agg[a]={k:round(float(np.mean([x[k] for x in sub])),3) for k in ("literal","semantic","ev_recall","ev_precision","chars")}
        agg[a]["n"]=len(sub)
        print(a,agg[a])
    json.dump(agg,open(HERE/"results"/"granularity.json","w"),indent=1)
if __name__=="__main__": main()
