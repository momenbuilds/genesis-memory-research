"""Re-rank a deterministic sample using P1's implementation on raw messages."""
import importlib.util
import json
from pathlib import Path
import hashlib
import sys

root = Path(__file__).resolve().parent
out = Path(sys.argv[2]) if len(sys.argv)>2 else root/'results'
spec = importlib.util.spec_from_file_location('pilot',root.parent/'public/pilot.py')
pilot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pilot)
data = pilot.fetch(Path(sys.argv[1]), 's_cleaned')
with (out/'raw.jsonl').open() as stream:
    sample = [json.loads(next(stream)) for _ in range(8)]
raw = {row['id']:row for row in sample}
checked = 0
for item in pilot.stream(data):
    q = item['question_id']
    if q not in raw:
        continue
    messages = [(s,item['haystack_dates'][s],j,turn['role'],turn['content'])
                for s,conversation in enumerate(item['haystack_sessions'])
                for j,turn in enumerate(conversation)]
    gold = {s for s,conversation in enumerate(item['haystack_sessions'])
            if any(t.get('has_answer') for t in conversation)}
    sizes, full = pilot.rank(item['question'],messages)
    for c in raw[q]['cells']:
        if c['rep'] != 0:
            continue
        others = sorted(set(range(len(item['haystack_sessions']))) - gold,
            key=lambda s:hashlib.sha256(f'p3|{q}|0|{s}'.encode()).hexdigest())
        kept = gold.union(others[:c['k']])
        indices = [i for i,m in enumerate(messages) if m[0] in kept]
        _, reduced = pilot.rank(item['question'],[messages[i] for i in indices])
        for pos,method in [(0,'bm25'),(1,'round_robin'),(3,'discount')]:
            assert c['fixed'][0][pos]==[i for i in full[method] if messages[i][0] in kept][:5]
            assert c['refit'][0][pos]==[indices[i] for i in reduced[method][:5]]
        for arm in ['fixed','refit']:
            for pick in c[arm][0]:
                assert all(sizes[i]==raw[q]['words'][str(i)] for i in pick)
        checked+=1
    if checked==64:
        break
assert checked==64
print('64 histories re-ranked in both arms with P1 code')
