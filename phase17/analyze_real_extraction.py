import json,re,sys,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; HERE=Path(__file__).resolve().parent
T={t['turn']:t for t in json.load(open(HERE/'data'/'real_turns.json'))}
D=json.load(open(HERE/'results'/'real_extraction_raw.json'))
def parse(txt):
 try: return json.loads(txt[txt.find('['):txt.rfind(']')+1])
 except Exception: return []
def norm(x): return re.sub(r'\s+',' ',(x or '').lower()).strip(' .,')
def match(a,b):
 a,b=norm(a),norm(b)
 return bool(a and b and (a==b or a in b or b in a))
def score(model_key):
 rows=[]; tp=fp=fn=0; unsupported=speaker_ok=time_ok=neg_ok=mod_ok=0; nf=0; dup=0
 for r in D[model_key]:
  t=T[r['turn']]; facts=parse(r['content']); ref=parse(next(x['content'] for x in D['reference'] if x['turn']==r['turn']))
  nf+=len(facts)
  used=set(); seen=set()
  for f in facts:
   o=f.get('object',''); key=norm(o)
   if key in seen: dup+=1
   seen.add(key)
   if key and key not in norm(t['text']): unsupported+=1
   if norm(f.get('speaker','')) in (norm(t['speaker']), 'i','me','my','we'): speaker_ok+=1
   hit=False
   for i,g in enumerate(ref):
    if i in used: continue
    if match(o,g.get('object','')):
     used.add(i); hit=True
     if norm(f.get('time'))==norm(g.get('time')): time_ok+=1
     if bool(f.get('negated'))==bool(g.get('negated')): neg_ok+=1
     if norm(f.get('modality'))==norm(g.get('modality')): mod_ok+=1
     break
   if hit: tp+=1
   else: fp+=1
  fn+=len(ref)-len(used)
  rows.append({'turn':r['turn'],'n':len(facts),'ref':len(ref),'missing':len(ref)-len(used)})
 out={'model':D[model_key][0]['model'],'n_facts':nf,'reference_facts':sum(len(parse(x['content'])) for x in D['reference']),
      'precision':round(tp/max(1,tp+fp),3),'recall':round(tp/max(1,tp+fn),3),
      'unsupported_rate':round(unsupported/max(1,nf),3),'speaker_accuracy':round(speaker_ok/max(1,nf),3),
      'time_agreement':round(time_ok/max(1,tp),3),'negation_agreement':round(neg_ok/max(1,tp),3),
      'modality_agreement':round(mod_ok/max(1,tp),3),'duplicate_rate':round(dup/max(1,nf),3),'rows':rows}
 return out
out={'reference_object_support':None,'candidate':score('candidate'),'reference_self':score('reference')}
# reference object support
ok=tot=0
for r in D['reference']:
 t=T[r['turn']]
 for f in parse(r['content']):
  tot+=1; ok+= int(norm(f.get('object','')) in norm(t['text']))
out['reference_object_support']=round(ok/max(1,tot),3)
json.dump(out,open(HERE/'results'/'real_extraction_metrics.json','w'),indent=1)
print(json.dumps({k:v for k,v in out.items() if k!='rows'},indent=1))
# audit sample 20 reference facts
sample=[]
for r in D['reference'][:20]:
 t=T[r['turn']]
 for f in parse(r['content'])[:1]:
  sample.append({'turn':r['turn'],'fact':f,'source':t['text']})
json.dump(sample,open(HERE/'results'/'reference_audit_sample.json','w'),indent=1)
