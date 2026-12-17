"""Phase 18: sync the real self-hosted Supermemory store (localhost:6767) to
the ten LoCoMo conversations with a fixed sample_id <-> namespace mapping.

Mapping is by original dataset order: locomo0=conv-26, locomo1=conv-30,
locomo2=conv-41, locomo3=conv-42, locomo4=conv-43, locomo5=conv-44,
locomo6=conv-47, locomo7=conv-48, locomo8=conv-49, locomo9=conv-50.

Document format is identical to phase7/sm_compare.py (one document per
session: "Chat session on <ISO day>.\\n" + "Speaker: text" lines). Existing
documents are verified by canonical /document/{id} content; only invalid or
missing documents are (re)submitted. No document is deleted unless its
canonical content differs from the expected source history.
"""
import argparse, hashlib, json, re, sys, time, urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT.parent / "memorybench/data/benchmarks/locomo/locomo10.json"
SOURCE_SHA = "79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4"
BASE = "http://localhost:6767"
KEYFILE = ROOT.parent / ".genesis-cache/sm-data/api-key"
STATE = Path(__file__).resolve().parent / "results/sm_store_state.json"


def key():
    return KEYFILE.read_text().strip()


def req(method, path, body=None, timeout=180):
    data = None if body is None else json.dumps(body).encode()
    r = urllib.request.Request(BASE + path, data=data, method=method,
        headers={"Authorization": "Bearer " + key(),
                 "Content-Type": "application/json",
                 "User-Agent": "genesis-phase18-sm-sync/1.0"})
    with urllib.request.urlopen(r, timeout=timeout) as f:
        return json.loads(f.read().decode())


def expected():
    raw = DATA.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SOURCE_SHA, "locomo hash mismatch"
    data = json.loads(raw)
    out = []
    for i, item in enumerate(data):
        c = item["conversation"]
        docs = {}
        for s in range(1, 101):
            k = "session_%d" % s
            if k not in c:
                break
            day = datetime.strptime(c[k + "_date_time"].split(" on ")[-1],
                                    "%d %B, %Y").date().isoformat()
            lines = [t["speaker"] + ": " + t["text"] for t in c[k]]
            content = "Chat session on %s.\n" % day + "\n".join(lines)
            docs["session_%d" % s] = {"id": "session_%d" % s, "date": day,
                                      "content": content}
        out.append({"index": i, "sample_id": item["sample_id"],
                    "namespace": "locomo%d" % i, "docs": docs,
                    "n_sessions": len(docs),
                    "qa": len(item["qa"])})
    return out


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def list_docs(ns):
    return req("POST", "/ns/%s/list/documents?limit=100" % ns, {})


def get_doc(ns, did):
    return req("GET", "/ns/%s/document/%s" % (ns, did))


def matches(stored, want):
    return (stored or "").rstrip() == want.rstrip()


def cmd_submit():
    plan = expected()
    out = {"mapping": {}, "submitted": {}, "repaired": {}, "already": {}}
    for item in plan:
        ns, docs = item["namespace"], item["docs"]
        out["mapping"][ns] = item["sample_id"]
        got = {d["id"] for d in list_docs(ns).get("documents", [])}
        bad = []
        for did, d in docs.items():
            if did in got:
                stored = get_doc(ns, did).get("content")
                if not matches(stored, d["content"]):
                    bad.append(did)
        missing = [did for did in docs if did not in got or did in bad]
        if bad:
            req("DELETE", "/ns/%s/document" % ns, {"ids": bad})
            out["repaired"][ns] = bad
        if not missing:
            out["already"][ns] = len(docs)
            continue
        payload = [docs[did] for did in missing]
        r = req("POST", "/ns/%s/document/batch" % ns, {"documents": payload})
        out["submitted"][ns] = r
        print(ns, item["sample_id"], "submitted", len(payload),
              "repaired", len(bad), "count", r.get("count"),
              "failed", r.get("failed"), flush=True)
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: (len(v) if isinstance(v, (list, dict)) else v)
                      for k, v in out.items()}))


def snapshot(plan, per_doc_mem=False):
    out = {}
    for item in plan:
        ns, docs = item["namespace"], item["docs"]
        ds = list_docs(ns).get("documents", [])
        statuses = {}
        for d in ds:
            st = (d.get("system") or {}).get("status")
            statuses[st] = statuses.get(st, 0) + 1
        mem = req("POST", "/ns/%s/list/memories?limit=1" % ns, {}).get("pagination", {}).get("totalItems", 0)
        chunks = req("POST", "/ns/%s/list/chunks?limit=1" % ns, {}).get("pagination", {}).get("totalItems", 0)
        zero = None
        if per_doc_mem:
            zero = []
            for did in docs:
                d = req("GET", "/ns/%s/document/%s?include=memories" % (ns, did))
                if not (d.get("memories") or []):
                    zero.append(did)
        out[ns] = {"sample_id": item["sample_id"],
                   "docs": len(ds), "want_docs": len(docs),
                   "ids_ok": {d["id"] for d in ds} == set(docs),
                   "statuses": statuses, "memories": mem, "chunks": chunks,
                   "zero_memory_docs": zero}
    return out


def cmd_verify():
    plan = expected()
    out = {"source_sha256": SOURCE_SHA, "namespaces": {}}
    for item in plan:
        ns, docs = item["namespace"], item["docs"]
        ds = list_docs(ns).get("documents", [])
        ids = {d["id"] for d in ds}
        mismatch = []
        for did, d in docs.items():
            if did not in ids:
                mismatch.append({"id": did, "why": "missing"})
                continue
            stored = get_doc(ns, did).get("content")
            if not matches(stored, d["content"]):
                mismatch.append({"id": did, "why": "content",
                                 "stored_sha": sha(stored or ""),
                                 "want_sha": sha(d["content"])})
        src_sha = sha(json.dumps(
            {did: {"date": d["date"], "content": d["content"]}
             for did, d in sorted(docs.items())}, sort_keys=True))
        statuses = {}
        for d in ds:
            st = (d.get("system") or {}).get("status")
            statuses[st] = statuses.get(st, 0) + 1
        mem = req("POST", "/ns/%s/list/memories?limit=1" % ns, {}).get("pagination", {}).get("totalItems", 0)
        chunks = req("POST", "/ns/%s/list/chunks?limit=1" % ns, {}).get("pagination", {}).get("totalItems", 0)
        out["namespaces"][ns] = {
            "sample_id": item["sample_id"], "expected_docs": len(docs),
            "actual_docs": len(ds), "ids_exact": ids == set(docs),
            "content_mismatches": mismatch, "statuses": statuses,
            "memories": mem, "chunks": chunks, "source_sha256": src_sha}
    STATE.parent.mkdir(parents=True, exist_ok=True)
    (STATE.parent / "sm_verify.json").write_text(json.dumps(out, indent=1))
    for ns, v in out["namespaces"].items():
        print(ns, v["sample_id"], "docs", v["actual_docs"], "/", v["expected_docs"],
              "ids_ok", v["ids_exact"], "mismatch", len(v["content_mismatches"]),
              "status", v["statuses"], "memories", v["memories"], "chunks", v["chunks"])
    print("all_exact", all(v["ids_exact"] and not v["content_mismatches"] and
                          v["statuses"].get("done") == v["expected_docs"]
                          for v in out["namespaces"].values()))


def cmd_wait(stable_s=120, per_doc=True):
    plan = expected()
    last_total = None
    stable_since = None
    t0 = time.time()
    while True:
        snap = snapshot(plan, per_doc_mem=per_doc)
        total_mem = sum(x["memories"] for x in snap.values())
        not_done = sum(sum(c for s, c in x["statuses"].items() if s != "done")
                       for x in snap.values())
        zero = sum(len(x["zero_memory_docs"] or []) for x in snap.values())
        now = time.time()
        if total_mem != last_total or not_done:
            last_total = total_mem
            stable_since = now
        print("t=%4ds mem=%d not_done=%d zero_mem_docs=%d stable=%ds" %
              (now - t0, total_mem, not_done, zero,
               (now - stable_since) if stable_since else 0), flush=True)
        STATE.parent.mkdir(parents=True, exist_ok=True)
        (STATE.parent / "sm_snapshot.json").write_text(json.dumps(snap, indent=1))
        if not_done == 0 and zero == 0 and stable_since and now - stable_since >= stable_s:
            print("STABLE_COMPLETE", flush=True)
            return
        time.sleep(15)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["submit", "verify", "wait"])
    ap.add_argument("--stable", type=int, default=120)
    ap.add_argument("--no-per-doc", action="store_true")
    a = ap.parse_args()
    if a.cmd == "submit":
        cmd_submit()
    elif a.cmd == "verify":
        cmd_verify()
    else:
        cmd_wait(a.stable, not a.no_per_doc)
