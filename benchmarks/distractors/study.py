"""P3. Inputs are a data cache and a NEW output directory."""
import csv
import hashlib
import importlib.util
import json
import math
import platform
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / "public/pilot.py"
P1DATA = PILOT.parent / 'results/s_cleaned.jsonl'
spec = importlib.util.spec_from_file_location('pilot', PILOT)
p1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p1)
METHODS = ['bm25', 'round_robin', 'guard', 'discount']
DOSES = [0, 1, 2, 4, 8, 16, 32, 'all']
ARMS = ['fixed', 'refit']


def score(indices, hits, sizes):
    n = len(indices)
    avg = sum(sizes[i] for i in indices) / n or 1
    freq = Counter()
    for i in indices:
        freq.update(hits[i].keys())
    idf = {w: math.log(1 + (n - f + .5) / (f + .5)) for w, f in freq.items()}
    return {i: sum(idf[w] * f * 2.2 / (f + 1.2 * (.25 + .75 * sizes[i] / avg))
                   for w, f in hits[i].items()) for i in indices}


def select(best, scores, session):
    depth, seen = {}, Counter()
    for i in best:
        depth[i] = seen[session[i]]
        seen[session[i]] += 1
    plain = best[:5]
    hard = sorted(best, key=depth.__getitem__)[:5]
    soft = sorted(best, key=lambda i: scores[i] / (1 + depth[i]), reverse=True)[:5]
    guard = plain.copy()
    alternative = None
    if len(plain) == 5 and depth[plain[4]]:
        alt = next((i for i in best[5:] if not depth[i]), None)
        if alt is not None:
            alternative = [alt, scores[alt], scores[plain[4]]]
            if scores[alt] > 0 and scores[alt] >= .95 * scores[plain[4]]:
                guard[4] = alt
    return [plain, hard, guard, soft], alternative


def evaluate(item, reference):
    qid = item['question_id']
    dates = item['haystack_dates']
    terms = set(p1.WORD.findall(item['question'].lower()))
    sizes, hits, session, keys, gold = [], [], [], [], []
    lengths = []
    for s, turns in enumerate(item['haystack_sessions']):
        lengths.append(len(turns))
        for j, turn in enumerate(turns):
            if turn.get('has_answer'):
                gold.append(len(sizes))
            words = p1.WORD.findall(turn['content'].lower())
            sizes.append(len(words))
            hits.append(Counter(w for w in words if w in terms))
            session.append(s)
            keys.append((dates[s], j))
    assert reference['gold'] == gold and len(sizes) == reference['messages']
    support = {session[i] for i in gold}
    extra = set(range(len(lengths))) - support
    newest = sorted(range(len(session)), key=keys.__getitem__, reverse=True)
    frozen = score(newest, hits, sizes)
    base = sorted(newest, key=frozen.__getitem__, reverse=True)
    row = dict(id=qid, gold=gold, lengths=lengths, words={}, cells=[])
    for rep in range(8):
        order = sorted(extra, key=lambda s: hashlib.sha256(
            f'p3|{qid}|{rep}|{s}'.encode()).digest())
        for dose in DOSES:
            if rep and dose in (0, 'all'):
                continue
            k = len(extra) if dose == 'all' else min(dose, len(extra))
            keep = support.union(order[:k])
            eligible = [i for i in newest if session[i] in keep]
            cell = dict(rep=rep, dose=dose, k=k, n=len(eligible))
            for arm in ARMS:
                if arm == 'fixed':
                    scores = frozen
                    best = [i for i in base if session[i] in keep]
                else:
                    scores = score(eligible, hits, sizes)
                    best = sorted(eligible, key=scores.__getitem__, reverse=True)
                picks, alt = select(best, scores, session)
                for method, chosen in zip(METHODS, picks):
                    if dose == 'all' and method != 'guard':
                        assert chosen == reference[method][:5]
                    row['words'].update({i: sizes[i] for i in chosen})
                cell[arm] = [picks, alt]
            if k == len(extra):
                assert cell['fixed'] == cell['refit']
            row['cells'].append(cell)
    return row


def tally(row, groups):
    session = [s for s, length in enumerate(row['lengths']) for _ in range(length)]
    gold = set(row['gold'])
    records = defaultdict(list)
    for c in row['cells']:
        for arm in ARMS:
            outcomes = []
            for picks in c[arm][0]:
                hits = len(gold.intersection(picks))
                outcomes.append((int(hits == len(gold)), hits/len(gold),
                                 sum(row['words'][i] for i in picks),
                                 len({session[i] for i in picks})))
            for method, values in zip(METHODS, outcomes):
                gap = values[0] - outcomes[0][0]
                records[arm, c['dose'], method].append(
                    (*values, gap, int(gap == 1), int(gap == -1), c['k'], c['n']))
    for key, attempts in records.items():
        groups[key].append(tuple(map(statistics.mean, zip(*attempts))))


def contrasts(groups):
    def d(arm, dose):
        return [t[4] for t in groups[arm, dose, 'round_robin']]
    def minus(a, b):
        return [x-y for x, y in zip(a, b)]
    results = {}
    for arm in ARMS:
        low, high = d(arm, 0), d(arm, 'all')
        results[arm + '_zero'] = low
        results[arm + '_full'] = high
        results[arm + '_change'] = minus(high, low)
    results['fixed_minus_refit_change'] = minus(results['fixed_change'],results['refit_change'])
    table = {}
    for name, values in results.items():
        rng = random.Random(20261215)
        n = len(values)
        boot = sorted(sum(rng.choices(values,k=n))/n for _ in range(4000))
        table[name] = dict(mean=statistics.mean(values), ci95=[boot[99], boot[3899]])
    return table


def run(cache, out):
    cache.mkdir(exist_ok=True, parents=True)
    data = p1.fetch(cache, 's_cleaned')
    out.mkdir(exist_ok=False, parents=True)
    start = time.process_time()
    refs = {x['id']:x for x in map(json.loads,P1DATA.read_text().splitlines())}
    groups = defaultdict(list)
    ids = set()
    with (out/'raw.jsonl').open('x') as f:
        for item in p1.stream(data):
            qid = item['question_id']
            assert qid not in ids
            ids.add(qid)
            if 'excluded' in refs[qid]:
                continue
            row = evaluate(item, refs[qid])
            f.write(json.dumps(row, separators=(',',':'))+'\n')
            tally(row, groups)
            if time.process_time() - start > 240:
                raise TimeoutError('CPU budget for scoring exceeded')
    assert ids == refs.keys() and len(ids)==500
    assert all(len(g)==470 for g in groups.values())
    cost = time.process_time()-start
    with (out/'summary.csv').open('x', newline='') as f:
        w = csv.writer(f)
        w.writerow('arm dose method complete recall words sessions gap win_rate loss_rate added candidates'.split())
        for arm in ARMS:
            for dose in DOSES:
                for method in METHODS:
                    w.writerow([arm,dose,method,*map(statistics.mean,zip(*groups[arm,dose,method]))])
    summary = contrasts(groups)
    (out/'contrasts.json').write_text(json.dumps(summary,indent=2)+'\n')
    meta = dict(base_commit_before_P3='ea75abb1919436b937dee9d6eed8aca1af07c4e9',
                source_sha256={p.name:p1.digest(p) for p in
                    [Path(__file__),HERE/'PROTOCOL.md',PILOT,P1DATA,data]},
                dataset_url=p1.BASE+data.name, python=platform.python_version(),
                methods=METHODS, n=470, excluded=30, model=None, seed=20261215,
                cpu_seconds_scoring=cost, cpu_seconds_total=time.process_time()-start)
    (out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__ == '__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
