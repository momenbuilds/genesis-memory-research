"""Disk cache and cost ledger for LLM/embedding calls.

Never pays twice for an identical request: responses are keyed by a SHA-256 of
the request payload and stored outside the archive (AGENTS.md keeps caches out
of the repo). A ledger records every *actual* (non-cached) call's tokens and
cost. No credentials are written here.
"""
import contextlib
import fcntl
import hashlib
import json
import os
import time
import uuid

CACHE_DIR = os.environ.get(
    "GENESIS_LLM_CACHE",
    "/Users/momen/Desktop/CODE/SaaS Development/research/memory/.genesis-cache/llm-cache")
LEDGER = os.path.join(CACHE_DIR, "ledger.jsonl")
RESERVED = os.path.join(CACHE_DIR, "reservations.jsonl")
LOCK = os.path.join(CACHE_DIR, "reservations.lock")
RESERVATION_TTL_S = float(os.environ.get("GENESIS_RESERVATION_TTL_S", "900"))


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


# --- In-flight cost reservations -------------------------------------------
# The ledger only knows about calls that have already returned, so concurrent
# requests could each pass a naive "spent + request" check and jointly exceed
# the cap. Each paid request therefore writes a reservation before it is sent
# and releases it afterwards. Reservations expire so a crashed process cannot
# lock budget forever.

@contextlib.contextmanager
def _locked():
    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(LOCK, "a+") as lf:
        fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lf.fileno(), fcntl.LOCK_UN)


def _active(now=None):
    now = time.time() if now is None else now
    if not os.path.exists(RESERVED):
        return []
    out = []
    for line in open(RESERVED):
        try:
            e = json.loads(line)
        except Exception:
            continue
        if e.get("ts", 0) + e.get("ttl_s", RESERVATION_TTL_S) > now:
            out.append(e)
    return out


def _rewrite(entries):
    tmp = RESERVED + ".tmp"
    with open(tmp, "w") as f:
        for e in entries:
            f.write(json.dumps(e) + "\n")
    os.replace(tmp, RESERVED)


def outstanding_usd():
    return sum(e.get("cost_usd", 0.0) or 0.0 for e in _active())


def reserve(cost_usd):
    rid = uuid.uuid4().hex
    with _locked():
        entries = _active()
        entries.append({"rid": rid, "cost_usd": float(cost_usd),
                        "ts": time.time(), "ttl_s": RESERVATION_TTL_S})
        _rewrite(entries)
    return rid


def release(rid):
    with _locked():
        _rewrite([e for e in _active() if e.get("rid") != rid])


def reserve_within(cost_usd, limit_usd):
    """Atomically reserve cost_usd if spent + outstanding + cost fits limit."""
    rid = uuid.uuid4().hex
    with _locked():
        spent = ledger_total()["cost_usd"]
        entries = _active()
        out = sum(e.get("cost_usd", 0.0) or 0.0 for e in entries)
        if spent + out + cost_usd > limit_usd:
            raise RuntimeError(
                f"budget guard: spent {spent:.4f} + reserved {out:.4f} + "
                f"request {cost_usd:.4f} > {limit_usd:.4f} USD")
        entries.append({"rid": rid, "cost_usd": float(cost_usd),
                        "ts": time.time(), "ttl_s": RESERVATION_TTL_S})
        _rewrite(entries)
    return rid
