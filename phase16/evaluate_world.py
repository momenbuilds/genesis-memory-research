"""Deterministic world-state benchmark: representation x budget comparison."""
import json,re,sys
from pathlib import Path
from math import log
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
HERE=Path(__file__).resolve().parent
D=json.load(open(sys.argv[1] if len(sys.argv)>1 else HERE/'data'/'world_dev.json'))
BUDGET_WORDS=300
STOP=set("a an the is are was were be to of in for on with at by from as and or not".split())
def tok(s): return [w for w in re.findall(r"[a-z0-9]+",s.lower()) if w not in STOP and len(w)>2]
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
   if w in tf:
    s+=log(1+(N-df.get(w,0)+.5)/(df.get(w,0)+.5))*tf[w]*2.5/(tf[w]+1.5*(.25+.75*len(d)/avg))
  out.append(s)
 return out
def words(s): return len(s.split())
def pick(units, scores, key, budget=BUDGET_WORDS):
 out=[]; used=0
 for i in sorted(range(len(units)),key=lambda i:-scores[i]):
  u=units[i]; n=words(u[key])
  if used+n>budget: continue
  out.append(u); used+=n
 return out
def answer_coverage(ans, text):
 vals=[v.strip() for v in str(ans).split(',')]
 if len(vals)==1: vals=str(ans).split(' and ')
 return sum(1 for v in vals if v.lower() in text.lower())/max(1,len(vals))
rows=[]
for m in D:
 turns=m['turns']; tdocs=[tok(t['text']) for t in turns]
 sents=[]; clauses=[]
 for t in turns:
  for s in re.split(r'(?<=[.!?])\s+',t['text']):
   if len(s.strip())>8:
    sents.append({'text':s,'parent':t}); clauses.append({'text':s,'parent':t})
 for q in m['questions']:
  support=set(q['support_turns']); ans=q['answer']
  arms={}
  sel=pick(turns,bm25(tdocs,q['question']),'text'); arms['turn']=sel
  selu=pick(sents,bm25([tok(x['text']) for x in sents],q['question']),'text')
  parents=[]; seen=set()
  for x in selu:
   if x['parent']['id'] not in seen: parents.append(x['parent']); seen.add(x['parent']['id'])
  arms['sentence']=parents
  # fact-index oracle: exact entity/predicate matching from generated question
  alias={'A':'Ari','B':'Bea','Cy':'Cyrus','Dee':'Dana','E':'Eli'}
  ents=[p for p in ['Ari','Bea','Cyrus','Dana','Eli'] if p in q['question'] or any(a in q['question'].split() and p==full for a,full in alias.items())]
  ent=ents[0] if ents else None
  pred=None
  ql=q['question'].lower()
  if 'collect' in ql: pred='possesses'
  elif 'hobb' in ql: pred='hobby'
  elif 'pet' in ql: pred='pet'
  elif 'food' in ql: pred='likes_food'
  elif 'visit' in ql or 'places' in ql: pred='visited'
  sel_fact=[]
  if ent and pred:
   for t in turns:
    txt=t['text'].lower()
    if t['speaker']==ent and (('i collect' in txt and pred=='possesses') or ('visited' in txt and pred=='visited') or ('hobby' in txt and pred=='hobby') or ('pet' in txt and pred=='pet') or ('like' in txt and pred=='likes_food')):
     sel_fact.append(t)
  arms['fact_index']=sel_fact
  arms['full']=turns
  for a,sel in arms.items():
   ids={t['id'] for t in sel}; text='\n'.join(t['text'] for t in sel)
   rows.append({'mode':m['mode'],'arm':a,'support_cov':len(support&ids)/max(1,len(support)),
    'answer_cov':answer_coverage(ans,text),'words':words(text)})
agg={}
for mode in sorted({r['mode'] for r in rows}):
 for arm in ('turn','sentence','fact_index','full'):
  s=[r for r in rows if r['mode']==mode and r['arm']==arm]
  agg[f'{mode}|{arm}']={k:round(sum(x[k] for x in s)/len(s),3) for k in ('support_cov','answer_cov','words')}
outname=sys.argv[2] if len(sys.argv)>2 else 'world_eval.json'
json.dump(agg,open(HERE/'results'/outname,'w'),indent=1)
for k,v in agg.items(): print(k,v)
