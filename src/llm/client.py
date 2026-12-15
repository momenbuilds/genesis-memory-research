"""Thin client for the OpenCode Go decision and embedding endpoints.

Uses the subscriber's own Go key (OPENCODE_API_KEY from the environment) within
the existing subscription. Per the Go docs, decision and embedding requests do
not need a session header and are explicitly intended for "a RAG library, a
memory provider or a script". We only call these endpoints, and only for
structured decisions and embeddings -- never for unrelated purposes.

Decision model: Jev (System One) answers typed questions over a `state`.
  noul   -> yes/no probability (0..1)
  choice -> one of the given criteria
  score  -> rubric level
Embeddings: OpenAI-compatible /embeddings endpoint (BGE M3, Qwen3 Embedding).
"""
import json
import os
import urllib.request

DECISION_URL = "https://opencode.ai/inference/go/systemone/v1/systemone"
EMBED_URL = "https://opencode.ai/inference/go/openai/v1/embeddings"


def _key():
    k = os.environ.get("OPENCODE_API_KEY")
    if not k:
        raise RuntimeError("OPENCODE_API_KEY not set")
    return k


def _post(url, payload):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Authorization": "Bearer " + _key(),
                 "Content-Type": "application/json",
                 "User-Agent": "genesis-memory-research/1.0"},
        method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())


def decide(state, questions, model="jev-1.14"):
    """Typed decisions. `questions` maps id -> {type, instructions, [criteria]}."""
    body = {"model": model, "state": state, "questions": questions}
    resp = _post(DECISION_URL, body)
    return resp.get("answers", {}), resp.get("usage", {})


def noul(state, instructions, model="jev-1.14"):
    """Single yes/no probability."""
    answers, usage = decide(state, {"q": {"type": "noul",
                                          "instructions": instructions}}, model)
    a = answers.get("q", {})
    return a.get("noul"), usage


def batch_noul(state, questions, model="jev-1.14"):
    """Many yes/no questions over one state, evaluated in one request."""
    body = {"model": model, "state": state, "questions": {
        k: {"type": "noul", "instructions": v} for k, v in questions.items()}}
    resp = _post(DECISION_URL, body)
    return {k: v.get("noul") for k, v in resp.get("answers", {}).items()}, \
        resp.get("usage", {})


def batch_choice(state, questions, criteria, model="jev-1.14"):
    """Many 3-way (or n-way) choice questions over one state, one request.

    Returns {id: probabilities_dict} where probabilities maps criterion->prob.
    """
    body = {"model": model, "state": state, "questions": {
        k: {"type": "choice", "instructions": v, "criteria": criteria}
        for k, v in questions.items()}}
    resp = _post(DECISION_URL, body)
    out = {}
    for k, v in resp.get("answers", {}).items():
        out[k] = v.get("probabilities", {})
    return out, resp.get("usage", {})


def embed(texts, model="qwen3-embedding-8b"):
    resp = _post(EMBED_URL, {"model": model, "input": texts})
    return [d["embedding"] for d in resp["data"]], resp.get("usage", {})
