"""Certificate-driven memory consolidation.

A row of the log is *provably droppable* for a workload of queries if the
backward certificate never needs to read it: for every query the sign is
already determined before reaching it. Dropping such rows cannot change any
decision in the workload. This measures the *permanent* context reduction the
certificate enables (stronger than the per-query skip of protocol 12), and is
the mechanism a hierarchical store would use to decide which memories to
compress/ignore vs retain.

Workload = many binary vote vectors at a fixed snapshot (many questions about
the same history). We report, per corpus, the fraction of rows droppable for
workloads of increasing size, and verify zero decision change.
"""
import json, random, subprocess, platform
from src.context.certificate import decide
from src.memory.filter import update, emit, replay
from benchmarks.generators.stream import stream


def transition(d, reset):
    a, s = len(d) * (reset - 1), sum(d)
    return [a * x + s for x in d]


def read_set(log, votes, reset=32):
    """Indices actually read by the certificate (newest-first)."""
    d = [2 * b - 1 for b in votes]
    size = len(log)
    read = set()
    for used in range(size):
        d = transition(d, reset)
        if min(d) >= 0 or max(d) < 0:
            break
        idx = size - used - 1
        read.add(idx)
        d = [v * l for v, l in zip(d, log[idx])]
    return read


def run(log, votes_list, reset=32):
    needed = set()
    for v in votes_list:
        needed |= read_set(log, v, reset)
    dropped = len(log) - len(needed)
    # verify: decisions under the pruned log match the full log for all queries
    agree = 0
    for v in votes_list:
        full = replay(log, v, reset)[0]
        pruned = [row for i, row in enumerate(log) if i in needed]
        got = replay(pruned, v, reset)[0]
        agree += int(full == got)
    return dropped, len(log), agree


if __name__ == '__main__':
    rng = random.Random(777)
    info = dict(commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'],
                 text=True).strip(), python=platform.python_version(),
                protocol='13', study='consolidation')
    with open('results/raw/consolidate.jsonl', 'x') as out:
        for mode in ['drift', 'stable', 'xor']:
            for seed in range(5000, 5032):
                rows = list(stream(seed, mode, 128, 6, .17, 37))
                p = [1] * 12
                log = []
                for t, (x, y, obs) in enumerate(rows):
                    log.append(emit(x, obs))
                    p = update(p, log[-1], 32)
                K = 12
                for q in (1, 4, 16, 64):
                    votes = [tuple(rng.randrange(2) for _ in range(K)) for _ in range(q)]
                    dropped, total, agree = run(log, votes)
                    print(json.dumps(dict(**info, mode=mode, seed=seed, q=q,
                                          dropped=dropped, total=total,
                                          agree=agree)), file=out)
    print('done')
