"""Execute the precommitted conv-41 development protocol.

Development only: architecture iteration must never use the frozen Phase-13
partition (conv-43/44/47/48/49/50).  Writes a separate run-id prefix and
refuses to exceed the ledger guard.
"""
import json, os, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MB = ROOT.parent / "memorybench"
DATA = MB / "data" / "benchmarks" / "locomo" / "locomo10.json"
HERE = Path(__file__).resolve().parent
PROTO = json.load(open(HERE / "dev_protocol.json"))
SOURCE = HERE / "data" / "locomo10.original.json"
SYSTEMS = os.environ.get("GENESIS_SYSTEMS", "genesis7").split(",")
READER, JUDGE = PROTO["reader"], PROTO["judge"]
LIMIT = len(PROTO["qa_indices_original"])
LEDGER_CAP = float(os.environ.get("GENESIS_LEDGER_CAP", "19.44"))


def sha(path):
    import hashlib
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def ledger():
    sys.path.insert(0, str(ROOT))
    from src.llm import cache
    return cache.ledger_total()["cost_usd"]


def main():
    if sha(SOURCE) != PROTO["source_sha256"]:
        raise SystemExit("source hash mismatch")
    data = json.load(open(SOURCE))
    item = dict(next(x for x in data if x["sample_id"] == PROTO["conversation"]))
    item["qa"] = [item["qa"][i] for i in PROTO["qa_indices_original"]]
    sample = HERE / "data" / "conv-41_dev60.json"
    sample.write_text(json.dumps([item], indent=1))
    backup = HERE / "data" / "locomo10.current.json"
    shutil.copyfile(DATA, backup)
    env = os.environ.copy()
    env["OPENAI_API_KEY"] = os.environ.get("EXPLABS_API_KEY", "")
    env["OPENAI_BASE_URL"] = "http://127.0.0.1:8799/v1"
    env["GENESIS_EMBED_CACHE"] = str(ROOT.parent / ".genesis-cache" / "embed-cache")
    try:
        shutil.copyfile(sample, DATA)
        for system in SYSTEMS:
            if ledger() >= LEDGER_CAP:
                raise SystemExit(f"ledger guard reached: {ledger():.4f}")
            run_id = f"mb-dev-{system}-{os.environ.get('GENESIS_DEV_TAG', 'v7')}"
            cmd = ["bun", "run", "src/index.ts", "run", "-p", system, "-b", "locomo",
                   "-m", READER, "-j", JUDGE, "-l", str(LIMIT), "-r", run_id]
            print(f"RUN {run_id} ledger={ledger():.4f}", flush=True)
            with open(HERE / "logs" / f"{run_id}.log", "w") as f:
                p = subprocess.run(cmd, cwd=MB, env=env, stdout=f, stderr=subprocess.STDOUT)
            if p.returncode != 0:
                raise SystemExit(f"{run_id} failed")
            print(f"DONE {run_id} ledger={ledger():.4f}", flush=True)
            if system == "genesis7":
                # ask the runner for all 60 questions
                pass
    finally:
        shutil.copyfile(backup, DATA)


if __name__ == "__main__":
    main()
