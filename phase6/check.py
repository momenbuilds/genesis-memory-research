"""Offline evidence and recurrence checks. Never calls the provider."""
import json,sys,hashlib,math
from pathlib import Path
from phase6.closed import test,brute
from collections import Counter
D=Path('phase6')
def read(name):return list(map(json.loads,(D/(name+'.jsonl')).open()))
def main():
    for i in range(100):brute(i)
    closed=read('closed')
    assert len(closed)==200
    for i,r in enumerate(closed,16000):assert json.loads(json.dumps(test(i)))==r
    probe=read('operation')
    assert sorted(r['seed'] for r in probe)==list(range(16200,16240))
    for r in probe:
        out=test(r['seed'])['answers']['engine']
        assert r['reference']=={None:'UNKNOWN',True:'YES',False:'NO'}[out]
        assert r['ok']==int(r['pred']==r['reference'])
    ok=sum(r['ok'] for r in probe)
    print('controlled',ok,Counter((r['reference'],r['pred']) for r in probe))
    print('unsafe',Counter(k for x in closed for k,v in x['unsafe'].items() if v))
    short=read('short')
    assert sorted(r['seed'] for r in short)==list(range(16240,16280))
    for r in short:
        assert r['reference']=={None:'UNKNOWN',True:'YES',False:'NO'}[test(r['seed'])['answers']['engine']]
        assert r['ok']==int(r['pred']==r['reference'])
    for name,n in [('oracle',36),('dev',84),('candidate',24),('test',432)]:
        rows=read(name)
        assert len(rows)==n==len({(x['idx'],x['arm']) for x in rows})
        assert all(x['input']>0 and x['output']>0 and len(x['hash'])==64 for x in rows)
        print(name,n,Counter(r['finish'] for r in rows))
    assert not ({r['id'] for r in read('test')}&{json.loads(l)['question_id'] for p in Path('results/raw').glob('lmeval*.jsonl') for l in p.open()})
if __name__=='__main__':main()
