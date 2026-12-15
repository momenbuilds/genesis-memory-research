"""Decision-margin calibration: does worst-case robustness (certification depth)
predict correctness better than the filter's average-case posterior probability?

For every query on a fixed-share reader we record (depth, confidence, correct):
  depth      = rows the backward certificate read before the sign was fixed
               (0 = immediately robust; large = knife-edge)
  confidence = |2p - 1| where p is the filter's normalized posterior probability
  correct    = reader action equals the clean latent label

The scientific question is whether the *certificate's* robustness (distance to
the decision boundary under adversarial unread evidence) is a better signal of
correctness than the *posterior's* probability. This is the "0.51 vs 0.99"
distinction from the literature review, measured for the first time here.
"""
import json, subprocess, time, platform
from collections import Counter, defaultdict
from src.context.certificate import decide
from src.memory.filter import predict, update, emit
from benchmarks.generators.stream import stream


def concordance_lower_is_better(score, correct):
    # P(correct item has strictly *smaller* score than an incorrect item)
    # + 0.5 * P(equal).  >0.5 means "low score -> correct".
    # O(n log n) via sort with tie grouping.
    pairs = sorted(zip(score, correct))
    n_corr = sum(correct)
    n_inc = len(correct) - n_corr
    if n_corr == 0 or n_inc == 0:
        return float('nan'), n_corr, n_inc
    wins = ties = 0.0
    i, inc_less, n = 0, 0, len(pairs)
    while i < n:
        s = pairs[i][0]
        j = i
        gc = gi = 0
        while j < n and pairs[j][0] == s:
            if pairs[j][1]:
                gc += 1
            else:
                gi += 1
            j += 1
        # correct items in this group beat incorrect items with strictly larger score
        wins += gc * (n_inc - inc_less - gi)
        ties += gc * gi
        inc_less += gi
        i = j
    return (wins + 0.5 * ties) / (n_corr * n_inc), n_corr, n_inc


def bucket(acc, edges):
    out = []
    lo = 0
    for hi in edges:
        out.append(sum(acc.get(k, 0) for k in range(lo, hi)))
        lo = hi
    out.append(sum(acc.get(k, 0) for k in range(lo, 100000)))
    return out


def measure(rows, mode, unit):
    k = len(rows[0][0])
    p, log = [1] * k, []
    depth_acc = defaultdict(Counter)   # depth -> correct count
    conf_acc = defaultdict(Counter)    # confidence bucket -> correct count
    pairs = []                          # (depth, confidence, correct)
    for t, (x, y, observed) in enumerate(rows):
        if mode != 'movies' or t:
            a, pr = predict(p, x)
            _, depth = decide(log, x)
            correct = int(a == y)
            conf = abs(2 * pr - 1)
            depth_acc[depth][correct] += 1
            # confidence buckets of width 0.05 on [0,1]
            cb = min(int(conf / 0.05), 19)
            conf_acc[cb][correct] += 1
            pairs.append((depth, conf, correct, t))
        log.append(emit(x, observed))
        p = update(p, log[-1], 32)
    depths = [d for d, _, _, _ in pairs]
    corrects = [c for _, _, c, _ in pairs]
    confs = [c for _, c, _, _ in pairs]
    # depth robustness: low depth -> correct expected
    rb_depth, gd, bd = concordance_lower_is_better(depths, corrects)
    # confidence: high conf -> correct, so score = -conf (low -> correct)
    rb_conf, gc, bc = concordance_lower_is_better([-c for c in confs], corrects)
    # history-normalized depth: depth/t isolates robustness from cold start
    frac = [d / t for d, _, _, t in pairs if t]
    fr_corr = [c for _, _, c, t in pairs if t]
    rb_frac, gf, bf = concordance_lower_is_better(frac, fr_corr)
    depth_edges = (0, 1, 2, 4, 8)
    depths_present = sorted(depth_acc)
    depth_buckets = []
    lo = 0
    for hi in depth_edges:
        s = n = 0
        for d in depths_present:
            if lo <= d < hi:
                s += depth_acc[d][1]
                n += sum(depth_acc[d].values())
        depth_buckets.append([lo, hi, n, s / n if n else None])
        lo = hi
    s = n = 0
    for d in depths_present:
        if d >= lo:
            s += depth_acc[d][1]
            n += sum(depth_acc[d].values())
    depth_buckets.append([lo, None, n, s / n if n else None])
    conf_buckets = []
    for cb in range(20):
        n = sum(conf_acc[cb].values())
        acc = conf_acc[cb][1] / n if n else None
        conf_buckets.append([round(cb * 0.05, 2), n, acc])
    return dict(mode=mode, unit=unit,
                n=len(pairs),
                depth_concordance=rb_depth, depth_correct=gd, depth_incorrect=bd,
                conf_concordance=rb_conf, conf_correct=gc, conf_incorrect=bc,
                frac_concordance=rb_frac, frac_correct=gf, frac_incorrect=bf,
                depth_buckets=depth_buckets, conf_buckets=conf_buckets,
                mean_depth=sum(depths) / len(depths),
                mean_conf=sum(confs) / len(confs),
                overall_accuracy=sum(corrects) / len(corrects))


if __name__ == '__main__':
    import sys
    info = dict(commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'],
                 text=True).strip(), python=platform.python_version(),
                protocol='10', model='fixed-share-32-9', study='margin')
    out = open('results/raw/margin.jsonl', 'x')
    for mode in ['drift', 'stable', 'xor']:
        for seed in range(5000, 5128):
            rows = list(stream(seed, mode, 256, 6, .17, 37))
            data = measure(rows, mode, seed)
            print(json.dumps(dict(**info, **data)), file=out)
    if len(sys.argv) > 1 and sys.argv[1].endswith('.zip'):
        from benchmarks.datasets.movies import movies
        for unit, rows in enumerate(movies(sys.argv[1])):
            data = measure(rows, 'movies', unit)
            print(json.dumps(dict(**info, **data)), file=out)
    out.close()
    print('done')
