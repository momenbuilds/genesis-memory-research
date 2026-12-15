"""Certifiability and tightness of multi-edit certificates on synthetic streams.

For m in {1,2,3} random edits (box [1,9]^K) we measure, per corpus:
  - what fraction of decisions each sound method can certify (decision invariant);
  - the width of each sound bound relative to the exact vertex range;
  - wall time.

Methods: vertex (exact, exponential), influence (telescoping monotone bound,
O(m t K)), interval (naive IA, O(t K)). Small streams keep exact integer
arithmetic fast while retaining full exactness.
"""
import json, random, subprocess, time, platform
from src.context.robust import (vertex_range, interval_range, influence_bound,
                                naive_triangle, _score)
from src.memory.filter import update, emit
from benchmarks.generators.stream import stream


def action(s):
    return int(s >= 0)


def probe(log, v, edits):
    out = {'exact': None, 'interval': None, 'influence': None, 'naive': None,
           's0': None}
    exact = vertex_range(log, v, edits, cap=1 << 10)
    if exact is not None:
        elo, ehi = exact
        out['exact'] = [elo, ehi]
        out['exact_cert'] = (elo >= 0) or (ehi < 0)
    ilo, ihi = interval_range(log, v, edits)
    out['interval'] = [ilo, ihi]
    out['interval_cert'] = (ilo >= 0) or (ihi < 0)
    s0, B = influence_bound(log, v, edits)
    out['s0'] = s0
    out['influence'] = [s0 - B, s0 + B]
    out['influence_cert'] = (s0 - B >= 0) or (s0 + B < 0)
    s0n, sl = naive_triangle(log, v, edits)
    out['naive_cert'] = (s0n - sl >= 0) or (s0n + sl < 0)
    out['m'] = len(edits)
    return out


if __name__ == '__main__':
    info = dict(commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'],
                 text=True).strip(), python=platform.python_version(),
                protocol='11', study='edit-certificate')
    rng = random.Random(12345)
    with open('results/raw/editcert.jsonl', 'x') as out:
        for mode in ['drift', 'stable', 'xor']:
            for seed in range(5000, 5040):
                rows = list(stream(seed, mode, 32, 4, .17, 37))
                p = [1] * 4
                log = []
                for t, (x, y, obs) in enumerate(rows):
                    log.append(emit(x, obs))
                    p = update(p, log[-1], 32)
                v = x
                for m in (1, 2, 3):
                    edits = {j: (1, 9) for j in rng.sample(range(len(log)), m)}
                    t0 = time.perf_counter()
                    r = probe(log, v, edits)
                    r['ns'] = int((time.perf_counter() - t0) * 1e9)
                    r.update(info, mode=mode, seed=seed)
                    print(json.dumps(r), file=out)
    print('done')
