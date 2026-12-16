"""Phase 10: paired analysis of the matched 40-question Supermemory comparison.

Reads the archived MemoryBench report summaries (or an external sibling run
when present); no network and no paid calls.  Genesis v7 reports were produced
in Phase 9; the Supermemory arms are `supermemory_existing` (read-only overlay
on the Phase-7 self-hosted store).
"""
import json, math, hashlib, os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MB = Path(os.environ.get("GENESIS_MB_RUNS", str(ROOT.parent / "memorybench" / "data" / "runs")))
OUT = Path(__file__).resolve().parent

ARMS = {
    "dev": ("mb-genesis7-20", "mb-p10-sm-dev"),
    "reserved": ("mb-res-genesis7", "mb-p10-sm-res"),
}


def load(run_id):
    """Load a report from the archive first; fall back to the external run dir.

    The archive copies `report_summary.json` next to this script, so the paired
    analysis is reproducible without the sibling MemoryBench checkout.
    """
    candidates = [
        OUT / "memorybench" / "runs" / run_id / "report_summary.json",
        MB / run_id / "report.json",
    ]
    for path in candidates:
        if path.exists():
            report = json.load(open(path))
            report["_source"] = str(path)
            rows = {e["questionId"]: e for e in report["evaluations"]}
            return report, rows
    raise FileNotFoundError(f"no archived or external report for {run_id}")


def sign_test(wins, losses):
    """Exact two-sided McNemar / sign test on discordant pairs."""
    n = wins + losses
    if n == 0:
        return 1.0
    probs = [math.comb(n, i) / 2**n for i in range(n + 1)]
    obs = probs[wins]
    return min(1.0, sum(p for p in probs if p <= obs + 1e-15))


result = {"arms": {}, "pooled": {}, "generated_from": {}}
all_pairs = []

for split, (gid, sid) in ARMS.items():
    gr, g = load(gid)
    sr, s = load(sid)
    assert list(g) == list(s), f"{split}: question sets differ"
    rows = []
    for qid in g:
        grows, srows = g[qid], s[qid]
        rows.append(
            {
                "questionId": qid,
                "questionType": grows["questionType"],
                "question": grows["question"],
                "genesis7": int(grows["score"]),
                "supermemory": int(srows["score"]),
                "genesis7_hypothesis": grows.get("hypothesis", ""),
                "supermemory_hypothesis": srows.get("hypothesis", ""),
                "genesis7_search_ms": grows.get("searchDurationMs"),
                "supermemory_search_ms": srows.get("searchDurationMs"),
            }
        )
        all_pairs.append((int(grows["score"]), int(srows["score"])))
    wins = sum(1 for r in rows if r["genesis7"] and not r["supermemory"])
    losses = sum(1 for r in rows if not r["genesis7"] and r["supermemory"])
    ties = len(rows) - wins - losses
    by_type = {}
    for r in rows:
        t = by_type.setdefault(r["questionType"], {"n": 0, "genesis7": 0, "supermemory": 0})
        t["n"] += 1
        t["genesis7"] += r["genesis7"]
        t["supermemory"] += r["supermemory"]
    result["arms"][split] = {
        "n": len(rows),
        "correct": {"genesis7": sum(r["genesis7"] for r in rows),
                    "supermemory": sum(r["supermemory"] for r in rows)},
        "accuracy": {"genesis7": gr["summary"]["accuracy"],
                     "supermemory": sr["summary"]["accuracy"]},
        "discordant": {"genesis7_only": wins, "supermemory_only": losses, "ties": ties},
        "sign_test_p": sign_test(wins, losses),
        "avg_context_tokens": {"genesis7": gr["tokens"]["avgContextTokens"],
                               "supermemory": sr["tokens"]["avgContextTokens"]},
        "search_latency_ms": {"genesis7": gr["memscoreComponents"]["latencyMs"],
                              "supermemory": sr["memscoreComponents"]["latencyMs"]},
        "by_type": by_type,
        "rows": rows,
    }
    result["generated_from"][split] = {"genesis7": gid, "supermemory": sid}

wins = sum(1 for gv, sv in all_pairs if gv and not sv)
losses = sum(1 for gv, sv in all_pairs if not gv and sv)
result["pooled"] = {
    "n": len(all_pairs),
    "correct": {"genesis7": sum(g for g, _ in all_pairs),
                "supermemory": sum(s for _, s in all_pairs)},
    "discordant": {"genesis7_only": wins, "supermemory_only": losses,
                   "ties": len(all_pairs) - wins - losses},
    "sign_test_p": sign_test(wins, losses),
}

json.dump(result, open(OUT / "matched_results.json", "w"), indent=2)

lines = ["# Matched 40-question result — Genesis v7 vs self-hosted Supermemory", ""]
lines += [
    "Same benchmark, reader (`deepseek-v4.1-flash-1214-uncensored`), judge "
    "(`deepseek-v4.1-flash`), prompts, `searchLimit=30`, and question set. "
    "Supermemory is the actual Phase-7 self-hosted server (v0.0.9) over its "
    "existing database; no document was re-ingested (namespace document counts "
    "unchanged: locomo0 19, locomo1 19, locomo2 32).",
    "",
    "| split | system | correct | acc | multi-hop | temporal | avg ctx tok | search ms |",
    "|---|---|---|---|---|---|---|---|",
]
for split in ("dev", "reserved"):
    a = result["arms"][split]
    bt = a["by_type"]
    mh = f"{bt['multi-hop']['genesis7']}/{bt['multi-hop']['n']}"
    mhs = f"{bt['multi-hop']['supermemory']}/{bt['multi-hop']['n']}"
    tp = f"{bt['temporal']['genesis7']}/{bt['temporal']['n']}" if "temporal" in bt else "-"
    tps = f"{bt['temporal']['supermemory']}/{bt['temporal']['n']}" if "temporal" in bt else "-"
    lines.append(
        f"| {split} 20 | Genesis v7 | {a['correct']['genesis7']}/{a['n']} | "
        f"{a['accuracy']['genesis7']:.2f} | {mh} | {tp} | "
        f"{a['avg_context_tokens']['genesis7']:,} | {a['search_latency_ms']['genesis7']:,} |"
    )
    lines.append(
        f"| {split} 20 | Supermemory local | {a['correct']['supermemory']}/{a['n']} | "
        f"{a['accuracy']['supermemory']:.2f} | {mhs} | {tps} | "
        f"{a['avg_context_tokens']['supermemory']:,} | {a['search_latency_ms']['supermemory']:,} |"
    )
lines += [
    "",
    f"Paired: dev {result['arms']['dev']['discordant']['genesis7_only']}-"
    f"{result['arms']['dev']['discordant']['supermemory_only']} (sign p="
    f"{result['arms']['dev']['sign_test_p']:.3f}); reserved "
    f"{result['arms']['reserved']['discordant']['genesis7_only']}-"
    f"{result['arms']['reserved']['discordant']['supermemory_only']} (p="
    f"{result['arms']['reserved']['sign_test_p']:.3f}); pooled "
    f"{result['pooled']['discordant']['genesis7_only']}-"
    f"{result['pooled']['discordant']['supermemory_only']} (p="
    f"{result['pooled']['sign_test_p']:.3f}).",
    "",
    "Reading: **no statistically detectable difference.** On the independent "
    "reserved set the two systems answered exactly the same 18/20 questions "
    "(both miss conv-30-q4 and conv-30-q11, multi-hop). On dev Supermemory "
    "missed 3 questions Genesis answered and answered 1 Genesis missed. "
    "Supermemory's extractions need 51–79% more reader context but search is "
    "21–43× faster because its embeddings are local.",
    "",
    "Tokens are reader context per question (MemoryBench `avgContextTokens`). "
    "Search latency is the report's mean search component; Genesis includes a "
    "network embedding round-trip, Supermemory's local bge embedding does not.",
    "",
]
(OUT / "MATCHED_SUPERMEMORY.md").write_text("\n".join(lines))
print(json.dumps({"arms": {k: {kk: vv for kk, vv in v.items() if kk != "rows"}
                          for k, v in result["arms"].items()},
                  "pooled": result["pooled"]}, indent=2))
