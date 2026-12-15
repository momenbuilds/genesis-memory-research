"""Offline history audit, Python 3.11+. Run from genesis with dataset and a fresh output path."""
from collections import Counter,defaultdict
from pathlib import Path
import csv, hashlib, json, sys
source,out = map(Path,sys.argv[1:])
out.mkdir(parents=True,exist_ok=False)
raw=Path('results/raw')
stats=Path('results/statistics')
def read(path):
    with open(path) as f:
        yield from map(json.loads,f)
def write(name, rows):
    with (out/(name+'.csv')).open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def lookup(path,keys):
    rows=list(read(path))
    d={tuple(x[k] for k in keys):x for x in rows}
    assert len(d)==len(rows)
    return d
plans=[json.load(open(stats/f'lmeval_split{s}.json')) for s in ('','_p5')]
with source.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()==plans[0]['sha256']==plans[1]['sha256']
# Retain only metadata, never export text.
q={r["question_id"]:(i,r['question_type'],set(r['answer_session_ids']),set(r['haystack_session_ids'])) for i,r in enumerate(json.load(source.open()))}
assert len(q)==500
def p1(name):
    rows=list(read('benchmarks/public/results/'+name+'.jsonl'))
    assert {r['id'] for r in rows}==set(q) and len(rows)==500
    return {r['id'] for r in rows if not r.get('excluded')}
seen=p1('s_cleaned')
p3={r['id'] for r in read('benchmarks/distractors/results/raw.jsonl')}
assert seen==p1('oracle')==p3 and len(seen)==470
early={r['question_id'] for r in read(raw/'lmeval_recall.jsonl')}
reserved=set(plans[0]['previously_used_excluded'])
assert reserved==set(range(20)) and {q[a][0] for a in early} <=reserved
split={}
entries=[]
buckets=['abs','none','incomplete','uncertain','turn_proxy','complete']
hist=defaultdict(Counter)
for name in ('dev','heldout','p5dev','p5conf'):
    assigned=plans[int(name.startswith('p5'))][name]
    pairs=lookup(raw/f'lmeval_{name}.jsonl',('question_id','system'))
    labels=lookup(raw/f'lmeval_{name}_eval.jsonl',('question_id','system'))
    assert pairs.keys()==labels.keys()
    subjects={i for i,m in pairs}
    assert not subjects.intersection(split) and {q[i][0] for i in subjects}==set(assigned) and not set(assigned)&reserved
    assert len(pairs)==len(subjects)*len({m for i,m in pairs})
    split.update(dict.fromkeys(subjects,name))
    for (i,m),r in sorted(pairs.items()):
        idx,kind,gold,history=q[i]
        e=labels[i,m]
        assert idx==r['idx'] and kind==r['question_type']==e['question_type'] and type(e['label']) is bool
        hit=r['gold_in_ctx']
        n=len(gold)
        if i.endswith('_abs'): bucket='abs'
        elif not n or not gold<=history: bucket='uncertain'
        elif not hit: bucket='none'
        elif 'gold_all_in_ctx' in r:
            if not r['gold_all_in_ctx']: bucket='incomplete'
            elif m.startswith('turn'): bucket='turn_proxy'
            else: bucket='complete'
        elif n==1 or m=='full': bucket='complete'
        elif r['n_sessions_used']<n: bucket='incomplete'
        else: bucket='uncertain'
        c=hist[name,m]
        c['n']+=1
        c['correct']+=int(e['label'])
        c[('pass_' if e['label'] else 'fail_')+bucket]+=1
        entries.append(dict(split=name,id=i,system=m,type=kind,gold_sessions=n,sessions_used=r['n_sessions_used'],judge=e['judge'],passed=int(e['label']),evidence=bucket))
write('joined',entries)
write('diagnosis',[dict(split=s,system=m,n=c['n'],correct=c['correct'],wrong=c['n']-c['correct'],**{a+b:c[a+b] for a in ('fail_','pass_') for b in buckets}) for (s,m),c in sorted(hist.items())])
prev=set().union(*(q[i][3] for i in split))
inventory=[]
for i,(idx,kind,gold,history) in q.items():
    inventory.append(dict(idx=idx,id=i,type=kind,abstention=int(i.endswith('_abs')),p1_scored=int(i in seen),p3_scored=int(i in p3),phase3_recall=int(i in early),reserved=int(idx in reserved),phase45=split.get(i,''),eligible_qa_only=int(idx not in reserved and i not in split),shared_history_ids=len(history&prev),shared_answer_ids=len(gold&prev)))
write('inventory',inventory)
print(len(entries),len(split),len(early),Counter(r['phase45'] or ('reserved' if r['reserved'] else 'remaining') for r in inventory))
print('candidate',Counter((r['abstention'],bool(r['shared_history_ids']),bool(r['shared_answer_ids'])) for r in inventory if r['eligible_qa_only']))
