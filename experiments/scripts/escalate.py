"""Benchmark the certified-adaptive-context reader against context policies.

Metrics per corpus: accuracy, mean rows read (context), decision agreement with
full replay (must be 1.0 by construction for the certificate), escalation rate
(knife-edge decisions), and Brier of the posterior.

Policies:
  full        full forward replay (reference, reads t rows)
  window_w    replay last w rows (truncated)
  certificate progressive backward read with exact stopping (this work)
  confidence  trust the warm posterior when |2p-1| >= tau, else full read
"""
import json, subprocess, time, platform
from collections import defaultdict
from src.context.certificate import decide
from src.memory.filter import predict, update, emit, replay
from benchmarks.generators.stream import stream
from benchmarks.datasets.movies import movies


def run(rows, mode, unit, tau=0.2):
    k = len(rows[0][0])
    p = [1] * k
    log = []
    agg = defaultdict(float)
    agg['n'] = 0
    for t, (x, y, observed) in enumerate(rows):
        if mode != 'movies' or t:
            full, pr = replay(log, x)
            cert, nread = decide(log, x)
            conf = abs(2 * pr - 1)
            # confidence policy: full read unless confident
            c_conf, c_read = (cert, 0) if conf >= tau else (full, t)
            agg['n'] += 1
            agg['full_reads'] += t
            agg['cert_reads'] += nread
            agg['conf_reads'] += c_read
            agg['w32_reads'] += min(32, t)
            agg['correct'] += int(cert == y)
            agg['full_correct'] += int(full == y)
            agg['agree'] += int(cert == full)          # must be 1.0
            agg['escalate'] += int(nread == t)
            agg['conf_escalate'] += int(conf < tau)
            agg['brier'] += (pr - y) ** 2
            agg['conf_correct'] += int(c_conf == y)
        log.append(emit(x, observed))
        p = update(p, log[-1], 32)
    return dict(mode=mode, unit=unit, **agg)


if __name__ == '__main__':
    import sys
    info = dict(commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'],
                 text=True).strip(), python=platform.python_version(),
                protocol='12', study='escalation', tau=0.2)
    with open('results/raw/escalate.jsonl', 'x') as out:
        for mode in ['drift', 'stable', 'xor']:
            for seed in range(5000, 5128):
                rows = list(stream(seed, mode, 256, 6, .17, 37))
                r = run(rows, mode, seed)
                print(json.dumps(dict(**info, **r)), file=out)
        if len(sys.argv) > 1 and sys.argv[1].endswith('.zip'):
            for unit, rows in enumerate(movies(sys.argv[1])):
                r = run(rows, 'movies', unit)
                print(json.dumps(dict(**info, **r)), file=out)
    print('done')
