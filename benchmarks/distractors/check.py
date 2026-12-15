"""Offline independent audit. No imports from study or pilot, no dataset required."""
import csv
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'results'
P1 = HERE.parent/'public/results/s_cleaned.jsonl'
metadata = json.loads((RESULTS/'metadata.json').read_text())
for source in [HERE/'study.py', HERE/'PROTOCOL.md', P1, HERE.parent/'public/pilot.py']:
    assert hashlib.sha256(source.read_bytes()).hexdigest() == metadata['source_sha256'][source.name]
p1 = {r['id']:r for r in map(json.loads,P1.read_text().splitlines()) if 'gold' in r}
methods = ['bm25','round_robin','guard','discount']
assert metadata['methods']==methods
seen = set()
totals = defaultdict(Counter)
num_cells = 0
guard_changes = 0
for line in (RESULTS/'raw.jsonl').open():
    r = json.loads(line)
    q = r['id']
    assert q not in seen
    seen.add(q)
    owner = [s for s,n in enumerate(r['lengths']) for _ in range(n)]
    assert len(owner)==p1[q]['messages'] and r['gold']==p1[q]['gold']
    target = set(r['gold'])
    support = {owner[i] for i in target}
    extras = set(range(len(r['lengths']))) - support
    guard_changes += sum(c['fixed'][0][0] != c['fixed'][0][2] for c in r['cells'] if c['dose']=='all')
    assert len(r['cells'])==50
    assert Counter(str(c['dose']) for c in r['cells']) == {
        '0':1, 'all':1, **{str(k):8 for k in [1,2,4,8,16,32]}}
    for rep in range(8):
        sessions = set(support)
        ordering = sorted(extras, key=lambda s:hashlib.sha256(
            ('p3|%s|%d|%d'%(q,rep,s)).encode()).hexdigest())
        previous = [set(),set(),set(),set()]
        for cell in sorted(r['cells'],key=lambda c: c['dose']=='all'):
            if cell['rep']!=rep and cell['dose'] not in (0,'all'):
                continue
            d = cell['dose']
            sessions.update(ordering if d=='all' else ordering[:d])
            assert len(sessions)-len(support)==cell['k']
            assert cell['n']==sum(r['lengths'][s] for s in sessions)
            if cell['k']==len(extras):
                assert cell['fixed']==cell['refit']
            for arm in ['fixed','refit']:
                picks, alt = cell[arm]
                b,h,g,disc = picks
                assert g[:4]==b[:4]
                if alt is None or alt[1]<=0 or alt[1]<.95*alt[2]:
                    assert b==g
                else:
                    assert len(b)==5 and alt[1]<=alt[2]
                    assert g[4]==alt[0] and owner[g[4]] not in {owner[i] for i in b}
                    assert owner[b[4]] in {owner[i] for i in b[:4]}
                assert len(set(owner[i] for i in h))==min(5,sum(r['lengths'][s]>0 for s in sessions))
                for j,(name,pick) in enumerate(zip(methods,picks)):
                    assert len(pick)==len(set(pick))==min(5,cell['n'])
                    assert all(owner[i] in sessions for i in pick)
                    if d=='all' and name!='guard':
                        assert pick==p1[q][name][:5]
                        assert [r['words'][str(i)] for i in pick]==p1[q][name+'_words'][:5]
                    if arm=='fixed' and name!='guard':
                        # Adding intact sessions can only displace existing positives
                        # under strict frozen orders that are independent of other sessions.
                        if d!=0:
                            assert target.intersection(pick)<=previous[j]
                        previous[j]=target.intersection(pick)
                    rec=totals[(arm,str(d),name)]
                    gap=int(target<=set(pick))-int(target<=set(b))
                    rec.update(dict(count=1,complete=int(target<=set(pick)),
                        recall=sum(i in target for i in pick)/len(target),
                        words=sum(r['words'][str(i)] for i in pick),
                        sessions=len({owner[i] for i in pick}),gap=gap,
                        win_rate=int(gap>0),loss_rate=int(gap<0),
                        added=cell['k'],candidates=cell['n']))
    num_cells+=len(r['cells'])
assert len(seen)==470 and seen==p1.keys()
with (RESULTS/'summary.csv').open() as f:
    for r in csv.DictReader(f):
        s=totals.pop((r['arm'],r['dose'],r['method']))
        n=s.pop('count')
        assert n==470*8
        for col,val in s.items():
            assert math.isclose(float(r[col]),val/n,abs_tol=1e-10)
assert not totals and guard_changes==57
print(len(seen),'questions,',num_cells,'raw cells verified plus 64 summary rows')
