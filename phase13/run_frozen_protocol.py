"""Execute the frozen six-conversation protocol (Phase 13).

No question selection after outcomes: the protocol file fixes the conversations
and qa indices.  Each conversation is written as a one-sample LoCoMo file, the
two systems are run with fresh ids, and the original file is restored in a
finally block.  The script refuses to run if the ledger guard is exceeded.
"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MB = ROOT.parent / "memorybench"
DATA = MB / "data" / "benchmarks" / "locomo" / "locomo10.json"
OUT = Path(__file__).resolve().parent
PROTO = json.load(open(OUT.parent / "phase12" / "multi_conversation_protocol.json"))
SHA = PROTO["source_sha256"]
SYSTEMS = os.environ.get("GENESIS_SYSTEMS", "genesis7,genesis_c").split(",")
READER = PROTO["reader"]
JUDGE = PROTO["judge"]
LIMIT = 20
LEDGER_CAP = 19.44


def sha(path):
    import hashlib
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def ledger():
    sys.path.insert(0, str(ROOT))
    from src.llm import cache
    return cache.ledger_total()["cost_usd"]


def make_sample(conv):
    data = json.load(open(DATA))
    item = next(x for x in data if x["sample_id"] == conv)
    item = dict(item)
    item["qa"] = item["qa"][:LIMIT]
    path = OUT / "data" / f"{conv}_q0_{LIMIT}.json"
    path.write_text(json.dumps([item], indent=1))
    return path


def main():
    if sha(DATA) != SHA:
        raise SystemExit(f"source hash mismatch: {sha(DATA)}")
    convs = sys.argv[1:] or PROTO["conversations"]
    env = os.environ.copy()
    env["OPENAI_API_KEY"] = os.environ.get("EXPLABS_API_KEY", "")
    env["OPENAI_BASE_URL"] = "http://127.0.0.1:8799/v1"
    env["GENESIS_EMBED_CACHE"] = str(ROOT.parent / ".genesis-cache" / "embed-cache")
    backup = OUT / "data" / "locomo10.original.json"
    shutil.copyfile(DATA, backup)
    try:
        for conv in convs:
            sample = make_sample(conv)
            shutil.copyfile(sample, DATA)
            if sha(DATA) != sha(sample):
                raise SystemExit("sample copy failed")
            for system in SYSTEMS:
                if ledger() >= LEDGER_CAP:
                    raise SystemExit(f"ledger guard reached: {ledger():.4f}")
                run_id = f"mb-p13-{conv}-{system}"
                log = OUT / "logs" / f"{run_id}.log"
                cmd = ["bun", "run", "src/index.ts", "run", "-p", system,
                       "-b", "locomo", "-m", READER, "-j", JUDGE,
                       "-l", str(LIMIT), "-r", run_id]
                print(f"RUN {run_id} ledger={ledger():.4f}", flush=True)
                with open(log, "w") as f:
                    p = subprocess.run(cmd, cwd=MB, env=env, stdout=f,
                                       stderr=subprocess.STDOUT)
                if p.returncode != 0:
                    raise SystemExit(f"{run_id} failed; see {log}")
                print(f"DONE {run_id} ledger={ledger():.4f}", flush=True)
            shutil.copyfile(backup, DATA)
            if sha(DATA) != SHA:
                raise SystemExit("restore failed")
    finally:
        shutil.copyfile(backup, DATA)
    print("protocol runs complete; source hash", sha(DATA))


if __name__ == "__main__":
    main()
