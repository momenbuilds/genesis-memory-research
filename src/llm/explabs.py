"""Experiential Labs client: cached, cost-tracked chat and embeddings.

OpenAI-compatible endpoints at https://api.experientiallabs.ai/v1, using the
user's authorized EXPLABS_API_KEY from the environment. Never logs or stores the
key. Every response and embedding is cached on disk; identical requests are
never billed twice. Costs are computed from a local price table and recorded in
the ledger. A hard budget guard refuses calls that would exceed the configured
cap.
"""
import json
import math
import os
import time
import urllib.error
import urllib.request

from src.llm import cache

BASE = "https://api.experientiallabs.ai/v1"
CHAT = BASE + "/chat/completions"
EMBED = BASE + "/embeddings"

# USD per 1M tokens (input, output). Source: /v1/models pricing, 2026-12-15.
PRICES = {
    "deepseek-v4.1-flash": (0.30, 1.20),
    "deepseek-v4.1-flash-0910": (0.30, 1.20),
    "deepseek-v4.1-flash-1017": (0.30, 1.20),
    "deepseek-v4.1-flash-1214": (0.36925, 1.477),
    "deepseek-v4.1-flash-1214-uncensored": (0.225, 0.90),
    "deepseek-v4.1-flash-1214-uncensored:free": (0.0, 0.0),
    "deepseek-v4-flash": (0.19, 0.51),
    "claude-haiku-5.5": (0.105, 0.50),
}
EMBED_PRICES = {  # USD per 1M input tokens
    "text-embedding-3-small": 0.02,
    "text-embedding-3-large": 0.13,
    "text-embedding-ada-002": 0.10,
}

BUDGET_USD = float(os.environ.get("GENESIS_BUDGET_USD", "19.44"))
# Separately billed coding-agent inference, reconciled against the owner's
# authorization. Subtracted from the local ledger cap so the reconciled total
# still fits the absolute budget.
BASE_ADJUSTMENT_USD = float(os.environ.get("GENESIS_LEDGER_ADJUSTMENT_USD",
                                           "0.1298"))


def _key():
    k = os.environ.get("EXPLABS_API_KEY")
    if not k:
        raise RuntimeError("EXPLABS_API_KEY not set")
    return k


def _post(url, payload, tries=4):
    last = None
    for attempt in range(tries):
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode(),
            headers={"Authorization": "Bearer " + _key(),
                     "Content-Type": "application/json",
                     "User-Agent": "genesis-memory-research/1.0"},
            method="POST")
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(min(30, 2 ** attempt + 2))
                continue
            raise
        except Exception as e:  # network
            last = e
            time.sleep(min(30, 2 ** attempt + 2))
    raise RuntimeError("request failed: %r" % (last,))


def _guard(extra_cost=0.0):
    tot = cache.ledger_total()["cost_usd"] + cache.outstanding_usd()
    if tot + extra_cost > BUDGET_USD - BASE_ADJUSTMENT_USD:
        raise RuntimeError(f"budget guard: spent {tot:.4f} + {extra_cost:.4f} > "
                           f"{BUDGET_USD - BASE_ADJUSTMENT_USD:.4f} USD")


def _limit():
    """Local ledger cap: configured budget minus the reconciliation offset."""
    return BUDGET_USD - BASE_ADJUSTMENT_USD


def _safe_price(model):
    """Price for budgeting. Unknown models use the most expensive known rate."""
    if model in PRICES:
        return PRICES[model]
    return (max(p[0] for p in PRICES.values()),
            max(p[1] for p in PRICES.values()))


def _estimate_chat(model, messages, max_tokens):
    """Conservative upper bound. ~1.5 chars/token over-reserves on purpose."""
    chars = sum(len(m.get("content") if isinstance(m.get("content"), str)
                     else str(m.get("content"))) for m in messages)
    pt = math.ceil(chars / 1.5) + 4 * len(messages)
    pin, pout = _safe_price(model)
    return pt / 1e6 * pin + max_tokens / 1e6 * pout


def _estimate_embed(model, texts):
    chars = sum(len(t) if isinstance(t, str) else len(str(t)) for t in texts)
    pt = math.ceil(chars / 1.5)
    return pt / 1e6 * EMBED_PRICES.get(model, max(EMBED_PRICES.values()))


def chat(model, messages, max_tokens=512, temperature=0.0, reasoning=None):
    """Cached chat completion. Returns dict with content/usage/cost/cached."""
    payload = {"model": model, "messages": messages,
               "max_tokens": max_tokens, "temperature": temperature}
    if reasoning is not None:
        payload["reasoning_effort"] = reasoning
    cached = cache.get("chat", payload)
    if cached is not None:
        cached = dict(cached)
        cached["cached"] = True
        return cached
    rid = cache.reserve_within(
        _estimate_chat(model, messages, max_tokens), _limit())
    try:
        resp = _post(CHAT, payload)
        usage = resp.get("usage", {})
        pt = usage.get("prompt_tokens", 0) or 0
        ct = usage.get("completion_tokens", 0) or 0
        pin, pout = PRICES.get(model, (0.0, 0.0))
        cost = pt / 1e6 * pin + ct / 1e6 * pout
        if "cost" in usage and isinstance(usage["cost"], (int, float)):
            cost = max(cost, float(usage["cost"]))
        msg = (resp.get("choices") or [{}])[0].get("message", {}) or {}
        val = {
            "model": model,
            "content": msg.get("content"),
            "reasoning_content": msg.get("reasoning_content"),
            "finish_reason": (resp.get("choices") or [{}])[0].get("finish_reason"),
            "prompt_tokens": pt, "completion_tokens": ct, "cost_usd": cost,
            "cached": False,
        }
        cache.put("chat", payload, val)
        cache.ledger_append({"kind": "chat", "model": model, "prompt_tokens": pt,
                             "completion_tokens": ct, "cost_usd": cost,
                             "ts": time.time()})
    finally:
        cache.release(rid)
    return val


def embed(texts, model="text-embedding-3-small"):
    """Embed with per-text caching (only cache misses are sent to the API)."""
    texts = list(texts)
    vecs = []
    missing = []
    miss_idx = []
    for i, t in enumerate(texts):
        c = cache.get("embed:" + model, t)
        if c is None:
            missing.append(t)
            miss_idx.append(i)
            vecs.append(None)
        else:
            vecs.append(c)
    if missing:
        rid = cache.reserve_within(_estimate_embed(model, missing), _limit())
        try:
            resp = _post(EMBED, {"model": model, "input": missing})
            data = resp.get("data", [])
            usage = resp.get("usage", {})
            tok = usage.get("prompt_tokens") or usage.get("total_tokens") or 0
            cost = tok / 1e6 * EMBED_PRICES.get(model, 0.0)
            if isinstance(usage.get("cost"), (int, float)):
                cost = max(cost, float(usage["cost"]))
            by_index = {d["index"]: d["embedding"] for d in data}
            for k, idx in enumerate(miss_idx):
                vec = by_index.get(k)
                if vec is None:
                    raise RuntimeError("embedding response missing index")
                vecs[idx] = vec
                cache.put("embed:" + model, missing[k], vec)
            cache.ledger_append({"kind": "embed", "model": model,
                                 "prompt_tokens": tok, "cost_usd": cost,
                                 "ts": time.time()})
        finally:
            cache.release(rid)
    return vecs
