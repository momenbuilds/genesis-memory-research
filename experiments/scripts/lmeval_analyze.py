"""Analyze LongMemEval results: per-system accuracy, tokens, sessions, costs,
per-type breakdown, paired bootstrap comparisons (question-level clusters).
"""
import json
import random
import sys
from collections import defaultdict

SHORT = {'single-session-user': 'ss-user', 'single-session-assistant': 'ss-asst',
         'single-session-preference': 'ss-pref', 'multi-session': 'multi',
         'temporal-reasoning': 'temporal', 'knowledge-update': 'k-update'}


def load(split):
    raw = [json.loads(l) for l in open(f"results/raw/lmeval_{split}.jsonl")]
    ev = {}
    try:
        for l in open(f"results/raw/lmeval_{split}_eval.jsonl"):
            r = json.loads(l)
            ev[(r["question_id"], r["system"])] = r["label"]
    except FileNotFoundError:
        pass
    return raw, ev


def summarize(split, systems=None):
    raw, ev = load(split)
    agg = defaultdict(lambda: dict(n=0, pt=0, ct=0, ns=0, gold=0, corr=0,
                                   cost=0.0, by_type=defaultdict(lambda: [0, 0]),
                                   per_q={}))
    for r in raw:
        s = r["system"]
        if systems and s not in systems:
            continue
        a = agg[s]
        a["n"] += 1
        a["pt"] += r.get("prompt_tokens") or 0
        a["ct"] += r.get("completion_tokens") or 0
        a["ns"] += r.get("n_sessions_used") or 0
        a["gold"] += r.get("gold_in_ctx") or 0
        a["cost"] += r.get("cost_usd") or 0.0
        lab = int(ev.get((r["question_id"], s), False))
        a["corr"] += lab
        a["by_type"][SHORT.get(r["question_type"], r["question_type"])][0] += lab
        a["by_type"][SHORT.get(r["question_type"], r["question_type"])][1] += 1
        a["per_q"][r["question_id"]] = lab
    return agg


def boot_diff(a_perq, b_perq, seed=0, B=4000):
    keys = sorted(set(a_perq) & set(b_perq))
    if not keys:
        return None
    diffs = [a_perq[k] - b_perq[k] for k in keys]
    rng = random.Random(seed)
    reps = []
    n = len(diffs)
    for _ in range(B):
        s = sum(diffs[rng.randrange(n)] for _ in range(n)) / n
        reps.append(s)
    reps.sort()
    mean = sum(diffs) / n
    return mean, reps[int(0.025 * B)], reps[int(0.975 * B)]


if __name__ == "__main__":
    split = sys.argv[1] if len(sys.argv) > 1 else "heldout"
    systems = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    agg = summarize(split, systems)
    print(f"=== {split} ===")
    print(f"{'system':18s} {'acc':>6s} {'ptok':>8s} {'sess':>5s} {'gold%':>5s} {'cost$':>7s}  by-type")
    for s in sorted(agg, key=lambda x: -agg[x]["corr"] / agg[x]["n"]):
        a = agg[s]; n = a["n"]
        bt = " ".join(f"{t}={v[0]/v[1]:.2f}" for t, v in sorted(a["by_type"].items()))
        print(f"{s:18s} {a['corr']/n:6.3f} {a['pt']/n:8.0f} {a['ns']/n:5.1f} "
              f"{a['gold']/n*100:5.0f} {a['cost']:7.4f}  {bt}")
    # paired diffs vs genesis
    if "genesis" in agg:
        print("\npaired difference vs genesis (mean [95% CI]):")
        for s in agg:
            if s == "genesis":
                continue
            d = boot_diff(agg["genesis"]["per_q"], agg[s]["per_q"])
            if d:
                print(f"  genesis - {s:18s} {d[0]:+.3f} [{d[1]:+.3f}, {d[2]:+.3f}]")
    json.dump({s: {"acc": agg[s]["corr"] / agg[s]["n"],
                   "mean_prompt_tokens": agg[s]["pt"] / agg[s]["n"],
                   "mean_sessions": agg[s]["ns"] / agg[s]["n"],
                   "gold_in_ctx_rate": agg[s]["gold"] / agg[s]["n"],
                   "cost_usd": agg[s]["cost"],
                   "by_type": {t: v[0] / v[1] for t, v in agg[s]["by_type"].items()}}
               for s in agg},
              open(f"results/statistics/lmeval_{split}_summary.json", "w"), indent=1)
