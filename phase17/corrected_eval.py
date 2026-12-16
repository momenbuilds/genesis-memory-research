"""Corrected representation evaluation: budget enforced after parent reconstruction."""
import json,re,sys
from pathlib import Path
from math import log
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
HERE=Path(__file__).resolve().parent
D=json.load(open(ROOT/'phase16/data/world_eval.json'))
BUDGET=300
STOP=set("a an the is are was were be to of in for on with at by from as and or not".split())
def tok(s): return [w for w in re.findall(r"[a-z0-9]+",s.lower()) if w not in STOP and len(w)>2]
def words(s): return len(s.split())
def bm25(docs,q):
 N=len(docs); avg=sum(len(d) for d in docs)/max(1,N); df={}
 for d in docs:
  for w in set(d): df[w]=df.get(w,0)+1
 qs=tok(q); out=[]
 for d in docs:
  tf={}
  for w in d: tf[w]=tf.get(w,0)+1
  s=0
  for w in qs:
   if w in tf: s+=log(1+(N-df.get(w,0)+.5)/(df.get(w,0)+.5))*tf[w]*2.5/(tf[w]+1.5*(.25+.75*len(d)/avg))
  out.append(s)
 return out
def take_turns(turns, scores, budget=BUDGET):
 out=[]; used=0
 for i in sorted(range(len(turns)),key=lambda i:-scores[i]):
  t=turns[i]; n=words(t['text'])
  if used+n>budget: continue
  out.append(t); used+=n
 return out
def eval_mode(m):
 turns=m['turns']; rows=[]
 for q in m['questions']:
  support=set(q['support_turns']); ans=q['answer']
  # turn arm
  sel=take_turns(turns,bm25([tok(t['text']) for t in turns],q['question']))
  tset={t['id'] for t in sel}; tw=sum(words(t['text']) for t in sel)
  # sentence arm: rank sentences, then parents, enforce budget on reconstructed source
  sents=[]
  for t in turns:
   for s in re.split(r'(?<=[.!?])\s+',t['text']):
    if len(s.strip())>8: sents.append({'text':s,'parent':t})
  scored=bm25([tok(x['text']) for x in sents],q['question'])
  order=sorted(range(len(sents)),key=lambda i:-scored[i]); seen=set(); ssel=[]; used=0
  for i in order:
   p=sents[i]['parent']
   if p['id'] in seen: continue
   n=words(p['text'])
   if used+n>BUDGET: continue
   seen.add(p['id']); ssel.append(p); used+=n
  sset={t['id'] for t in ssel}; sw=sum(words(t['text']) for t in ssel)
  def cov(ids,text):
   vals=[v.strip() for v in str(ans).split(',')]
   return sum(1 for v in vals if v.lower() in text.lower())/max(1,len(vals))
  rows.append({'turn_cov':len(support&tset)/max(1,len(support)),'sent_cov':len(support&sset)/max(1,len(support)),
               'turn_words':tw,'sent_words':sw,'answer_turn':cov(tset,'\n'.join(t['text'] for t in sel)),
               'answer_sent':cov(sset,'\n'.join(t['text'] for t in ssel))})
 return {k:round(sum(r[k] for r in rows)/len(rows),3) for k in rows[0]}
out={}
for m in D: out[m['mode']]=eval_mode(m)
json.dump(out,open(HERE/'results'/'corrected_budget.json','w'),indent=1)
for k,v in out.items(): print(k,v)
