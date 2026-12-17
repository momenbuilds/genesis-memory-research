"""Run one matched MemoryBench evaluation with swap-safe data file and exact
ledger-delta accounting.

Usage:
  python3 evaluation/run_eval.py --system genesis7 --data evaluation/data/locomo_all20.json \
      --limit 200 --run-id mb-p18-all20-genesis7

Restores the benchmark data file in a finally block and verifies its SHA-256.
Ledger delta is computed from new JSONL entries appended during the run, so
concurrent-unrelated activity is visible and attributable by model.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MB = ROOT.parent / "memorybench"
DATA = MB / "data/benchmarks/locomo/locomo10.json"
SOURCE_SHA = "79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4"
LEDGER = ROOT.parent / ".genesis-cache/llm-cache/ledger.jsonl"
KEY = ROOT.parent / ".genesis-cache/sm-data/api-key"
READER = "deepseek-v4.1-flash-1214-uncensored"
JUDGE = "deepseek-v4.1-flash-1017"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--system", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--limit", type=int, required=True)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--concurrency", type=int, default=8)
    ap.add_argument("--ingest-concurrency", type=int, default=4)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--from-phase")
    ap.add_argument("--tag", default="")
    a = ap.parse_args()

    data_path = Path(a.data).resolve()
    sample_sha = sha(data_path)
    saved_sha = sha(DATA)
    if saved_sha != SOURCE_SHA:
        raise SystemExit("benchmark data file is not the canonical LoCoMo source: " + saved_sha)
    backup = Path("/private/tmp") / ("locomo10.before_" + a.run_id + ".json")
    shutil.copyfile(DATA, backup)

    env = os.environ.copy()
    env["OPENAI_API_KEY"] = os.environ.get("EXPLABS_API_KEY", "")
    env["OPENAI_BASE_URL"] = "http://127.0.0.1:8799/v1"
    env["GENESIS_EMBED_CACHE"] = str(ROOT.parent / ".genesis-cache/embed-cache")
    env["GENESIS_FACTS_DIR"] = str(ROOT / "evaluation/data/facts")
    if a.system == "supermemory_existing":
        env["SUPERMEMORY_API_KEY"] = KEY.read_text().strip()
        env["SUPERMEMORY_BASE_URL"] = "http://localhost:6767"
    log_path = ROOT / "evaluation/results" / (a.run_id + ".log")
    ledger_offset = LEDGER.stat().st_size if LEDGER.exists() else 0
    t0 = time.time()
    cmd = ["bun", "run", "src/index.ts", "run", "-p", a.system, "-b", "locomo",
           "-m", READER, "-j", JUDGE, "-l", str(a.limit), "-r", a.run_id,
           "--concurrency-answer", str(a.concurrency),
           "--concurrency-evaluate", str(a.concurrency),
           "--concurrency-search", str(a.concurrency),
           "--concurrency-ingest", str(a.ingest_concurrency)]
    if a.force:
        cmd.append("--force")
    if a.from_phase:
        cmd += ["-f", a.from_phase]
    print("RUN", a.run_id, "ledger_offset", ledger_offset, flush=True)
    rc = None
    try:
        shutil.copyfile(data_path, DATA)
        assert sha(DATA) == sample_sha
        with open(log_path, "w") as f:
            p = subprocess.run(cmd, cwd=MB, env=env, stdout=f, stderr=subprocess.STDOUT)
        rc = p.returncode
    finally:
        shutil.copyfile(backup, DATA)
        assert sha(DATA) == SOURCE_SHA, "failed to restore canonical LoCoMo"
    wall = round(time.time() - t0, 1)
    rows = []
    if LEDGER.exists():
        with open(LEDGER, "rb") as f:
            f.seek(ledger_offset)
            for line in f.read().decode().splitlines():
                try:
                    rows.append(json.loads(line))
                except Exception:
                    pass
    by_model = {}
    for r in rows:
        m = r.get("model", "?")
        d = by_model.setdefault(m, {"calls": 0, "cost_usd": 0.0,
                                    "prompt_tokens": 0, "completion_tokens": 0})
        d["calls"] += 1
        d["cost_usd"] += r.get("cost_usd", 0.0) or 0.0
        d["prompt_tokens"] += r.get("prompt_tokens", 0) or 0
        d["completion_tokens"] += r.get("completion_tokens", 0) or 0
    delta = sum(r.get("cost_usd", 0.0) or 0.0 for r in rows)
    rec = {"run_id": a.run_id, "system": a.system, "data": str(data_path),
           "data_sha256": sample_sha, "limit": a.limit, "wall_s": wall,
           "returncode": rc, "ledger_offset_before": ledger_offset,
           "new_ledger_entries": len(rows), "delta_usd": round(delta, 8),
           "by_model": {m: {**d, "cost_usd": round(d["cost_usd"], 8)}
                        for m, d in by_model.items()},
           "reader": READER, "judge": JUDGE}
    out = ROOT / "evaluation/results" / ("ledger_" + a.run_id + a.tag + ".json")
    out.write_text(json.dumps(rec, indent=1))
    print(json.dumps(rec, indent=1), flush=True)
    if rc != 0:
        raise SystemExit("run failed rc=%s; log=%s" % (rc, log_path))


if __name__ == "__main__":
    main()
