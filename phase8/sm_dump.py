"""Dump the existing self-hosted Supermemory database (read-only, no LLM calls)."""
import json, sys, urllib.request
KEY=open('/Users/momen/Desktop/CODE/SaaS Development/research/memory/.genesis-cache/sm-data/api-key').read().strip()
BASE="http://localhost:6767"
def post(path, payload):
    req=urllib.request.Request(BASE+path, data=json.dumps(payload).encode(),
        headers={"Authorization":"Bearer "+KEY,"Content-Type":"application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read().decode())
def all_pages(ns, typ):
    out=[]; page=1
    while True:
        r=post(f"/ns/{ns}/list/{typ}?limit=100&page={page}", {})
        arr=r.get(typ, [])
        out+=arr
        p=r.get("pagination",{})
        if page>=p.get("totalPages",1): break
        page+=1
    return out
res={"namespaces":{}}
for ns in ("locomo0","locomo1","locomo2","probe","testuser"):
    try:
        mems=all_pages(ns,"memories")
        docs=all_pages(ns,"documents")
        chunks=all_pages(ns,"chunks")
        res["namespaces"][ns]={"n_memories":len(mems),"n_documents":len(docs),"n_chunks":len(chunks),
                               "memories":mems,"documents":docs,"chunks":chunks}
        print(ns, len(mems), len(docs), len(chunks), flush=True)
    except Exception as e:
        print(ns, "err", e, flush=True)
json.dump(res, open("phase8/sm_memories.json","w"))
print("saved phase8/sm_memories.json")
