"""Evidence availability is a diagnostic flag, never a unique root cause."""
from phase6.check import read,D
import csv,collections,math,json

def probes():
    result={}
    for name,start in [('operation',16200),('short',16240)]:
        r=read(name)
        assert sorted(x['seed'] for x in r)==list(range(start,start+40))
        n=len(r)
        p=sum(x['ok'] for x in r)/n
        a=(p+1.96**2/(2*n))/(1+1.96**2/n)
        b=1.96*math.sqrt(p*(1-p)/n+1.96**2/(4*n*n))/(1+1.96**2/n)
        result[name]=dict(accuracy=p,wilson95=[a-b,a+b],input=sum(x['input'] for x in r),
                          output=sum(x['output'] for x in r),finish=collections.Counter(x['finish'] for x in r),
                          invalid=sum(x['pred']=='INVALID' for x in r),
                          wrong_valid=sum(x['pred']!='INVALID' and not x['ok'] for x in r))
    (D/'probe_summary.json').write_text(json.dumps(result,indent=2))
def diagnostics():
    out=[]
    for tag in ['oracle','dev','candidate','test']:
        data=read(tag)
        for a in sorted(set(r['arm'] for r in data)):
            bins=collections.Counter()
            for r in data:
                if r['arm']!=a:continue
                abstain='_abs' in r['id']
                bins['n']+=1
                if abstain:bins['abstain']+=1
                else:bins['normal']+=1
                if r['ok']:
                    bins['correct_abs' if abstain else 'correct_normal']+=1
                    continue
                if abstain:k='abstain_fail'
                elif r['sessions']==0:k='missing_session'
                elif r['turns']==0:k='missing_turn'
                elif r['turns']==1:k='all_marked'
                else:k='uncertain'
                bins[k]+=1
            out.append(dict(split=tag,arm=a,**{k:bins[k] for k in
                'n normal correct_normal abstain correct_abs abstain_fail missing_session missing_turn all_marked uncertain'.split()}))
    with (D/'diagnosis.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
if __name__=='__main__':
    probes()
    diagnostics()
