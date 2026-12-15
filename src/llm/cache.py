"""Disk cache and cost ledger for LLM/embedding calls.

Never pays twice for an identical request: responses are keyed by a SHA-256 of
the request payload and stored outside the archive (AGENTS.md keeps caches out
of the repo). A ledger records every *actual* (non-cached) call's tokens and
cost. No credentials are written here.
"""
import hashlib
import json
import os
import time

CACHE_DIR = os.environ.get(
    "GENESIS_LLM_CACHE",
    "/Users/momen/Desktop/CODE/SaaS Development/research/memory/.genesis-cache/llm-cache")
LEDGER = os.path.join(CACHE_DIR, "ledger.jsonl")


def _key(kind, payload):
    h = hashlib.sha256()
    h.update(kind.encode())
    h.update(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode())
    return h.hexdigest()


def get(kind, payload):
    os.makedirs(CACHE_DIR, exist_ok=True)
    path = os.path.join(CACHE_DIR, _key(kind, payload) + ".json")
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return None


def put(kind, payload, value):
    os.makedirs(CACHE_DIR, exist_ok=True)
    path = os.path.join(CACHE_DIR, _key(kind, payload) + ".json")
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(value, f)
    os.replace(tmp, path)
    return value


def ledger_append(entry):
    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(LEDGER, "a") as f:
        f.write(json.dumps(entry) + "\n")


def ledger_total():
    if not os.path.exists(LEDGER):
        return {"calls": 0, "cost_usd": 0.0, "by_model": {}}
    calls = 0
    cost = 0.0
    by_model = {}
    for line in open(LEDGER):
        try:
            e = json.loads(line)
        except Exception:
            continue
        calls += 1
        c = e.get("cost_usd", 0.0) or 0.0
        cost += c
        m = e.get("model", "?")
        d = by_model.setdefault(m, {"calls": 0, "cost_usd": 0.0,
                                    "prompt_tokens": 0, "completion_tokens": 0})
        d["calls"] += 1
        d["cost_usd"] += c
        d["prompt_tokens"] += e.get("prompt_tokens", 0) or 0
        d["completion_tokens"] += e.get("completion_tokens", 0) or 0
    return {"calls": calls, "cost_usd": cost, "by_model": by_model}
