"""Local accounting proxy for Supermemory's LLM calls to Experiential Labs.

Supermemory's self-hosted server calls the OpenAI-compatible endpoint directly
with the EXPLABS key, bypassing src.llm.cache. This proxy forwards those calls,
computes cost from usage (or the price table), and appends to the same ledger so
cumulative spend and the budget guard stay in one place. Also logs raw calls.
Never prints the credential.
"""
import json, os, sys, time, urllib.error, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from src.llm import cache
from src.llm.explabs import PRICES, EMBED_PRICES

UP = "https://api.experientiallabs.ai"
LOG = os.path.join(cache.CACHE_DIR, "sm_calls.jsonl")
BUDGET = float(os.environ.get("GENESIS_BUDGET_USD", "19.6995"))
LEDGER_CAP = float(os.environ.get("GENESIS_LEDGER_CAP", "19.44"))  # Conservative ledger cap: 19.44 + 0.1298 historical = 19.5698 < 19.6995


def _cost(model, usage):
    pt = usage.get("prompt_tokens", 0) or 0
    ct = usage.get("completion_tokens", 0) or 0
    if "embed" in model or model in EMBED_PRICES:
        c = pt / 1e6 * EMBED_PRICES.get(model, 0.0)
    else:
        pi, po = PRICES.get(model, (0.0, 0.0))
        c = pt / 1e6 * pi + ct / 1e6 * po
    if isinstance(usage.get("cost"), (int, float)):
        c = max(c, float(usage["cost"]))
    return pt, ct, c


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _forward(self, method):
        # Hard spending guard: refuse any new paid request once ledger is near the cap.
        if cache.ledger_total().get("cost_usd", 0.0) >= LEDGER_CAP:
            body = json.dumps({"error": "genesis spending guard: budget reached"}).encode()
            self.send_response(429); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
            return
        n = int(self.headers.get("Content-Length", "0") or 0)
        body = self.rfile.read(n) if n else None
        hdrs = {"Content-Type": self.headers.get("Content-Type", "application/json"),
                "User-Agent": "genesis-sm-proxy/1.0",
                "Authorization": "Bearer " + os.environ.get("EXPLABS_API_KEY", "")}
        req = urllib.request.Request(UP + self.path, data=body, headers=hdrs, method=method)
        try:
            r = urllib.request.urlopen(req, timeout=300)
            status = r.status
            ctype = r.headers.get("Content-Type", "application/json")
            data = r.read()
        except urllib.error.HTTPError as e:
            status = e.code
            ctype = "application/json"
            data = e.read()
        except Exception as e:
            status = 502
            ctype = "application/json"
            data = json.dumps({"error": str(e)}).encode()
        # accounting
        if body and (b"/chat/completions" in self.path.encode() or b"/responses" in self.path.encode() or b"/embeddings" in (self.path or "").encode()):
            try:
                p = json.loads(body.decode())
                j = json.loads(data.decode())
                usage = j.get("usage", {}) or {}
                if "input_tokens" in usage and "prompt_tokens" not in usage:
                    usage = {"prompt_tokens": usage.get("input_tokens", 0),
                             "completion_tokens": usage.get("output_tokens", 0),
                             "total_tokens": usage.get("total_tokens", 0)}
                model = p.get("model", "?")
                pt, ct, c = _cost(model, usage)
                rec = {"kind": "sm_proxy", "model": model, "prompt_tokens": pt,
                       "completion_tokens": ct, "cost_usd": c, "ts": time.time()}
                cache.ledger_append(rec)
                with open(LOG, "a") as f:
                    f.write(json.dumps(rec) + "\n")
            except Exception:
                pass
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        self._forward("POST")

    def do_GET(self):
        self._forward("GET")


if __name__ == "__main__":
    port = int(os.environ.get("SM_PROXY_PORT", "8799"))
    print("proxy on", port, flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
