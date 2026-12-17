"""Phase 18: why Phase-17 extraction failed, five variants x five turns.

Evidence this tests (offline, phase17/results/real_extraction_raw.json):
  claude-haiku-5.5 mean completion_tokens 1,130 with max exactly 1,200
  (harness cap) and 32/100 empty; deepseek-v4.1-flash 63/100 empty with a
  stale 3,000-token cap dominated by reasoning. Both are budget starvation,
  not necessarily task failure. This run separates output-budget failure from
  prompt/format failure at ~$0.03 total.

Protocol frozen in PROTOCOL below; results are a fresh run record.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.llm.explabs import chat
from src.llm.cache import ledger_total

HERE = Path(__file__).resolve().parent
T = json.load(open(HERE / "data" / "real_turns.json"))
IDX = [0, 20, 40, 60, 80]
SAMPLE = [T[i] for i in IDX]
BATCH_IDX = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90]
BATCH = [T[i] for i in BATCH_IDX]

PROTOCOL = {
    "name": "phase18-extraction-diagnostics-v1",
    "turns": [t["turn"] for t in SAMPLE],
    "batch_turns": [t["turn"] for t in BATCH],
    "spend_cap_usd": 0.20,
    "variants": [
        {"id": "D1_ds_none_2000", "model": "deepseek-v4.1-flash",
         "max_tokens": 2000, "reasoning": "none", "format": "array", "mode": "single"},
        {"id": "D2_ds_high_6000", "model": "deepseek-v4.1-flash",
         "max_tokens": 6000, "reasoning": "high", "format": "array", "mode": "single"},
        {"id": "D3_haiku_3000", "model": "claude-haiku-5.5",
         "max_tokens": 3000, "reasoning": None, "format": "array", "mode": "single"},
        {"id": "D4_haiku_jsonl_2600", "model": "claude-haiku-5.5",
         "max_tokens": 2600, "reasoning": None, "format": "jsonl", "mode": "single"},
        {"id": "D5_haiku_batch10_8000", "model": "claude-haiku-5.5",
         "max_tokens": 8000, "reasoning": None, "format": "map", "mode": "batch"},
    ],
}

SCHEMA = ('{"subject":string,"predicate":string,"object":string,"speaker":string,'
          '"time":string|null,"negated":boolean,'
          '"modality":"asserted|cancelled|hypothetical|planned",'
          '"source_quote":string,"confidence":0.0-1.0}')

BASE = ('Extract every explicit, source-grounded fact from the turn. '
        'Each item: ' + SCHEMA + '.\n'
        'Rules: use the named speaker, not "I"; resolve pronouns only when '
        'unambiguous; do not invent dates; mark plans/cancelled/hypothetical; '
        'every object must appear in the source quote; no commentary.')

ARRAY_PROMPT = BASE + '\nReturn ONLY a JSON array of items.\nTurn date: {date}\nSpeaker: {speaker}\nSource: {text}'
JSONL_PROMPT = BASE + '\nReturn ONLY line-delimited JSON: one JSON object per line, no array brackets, no commentary.\nTurn date: {date}\nSpeaker: {speaker}\nSource: {text}'
MAP_PROMPT = BASE + ('\nReturn ONLY a JSON object mapping each turn id to its array of items, '
                     'e.g. {"id":[{...}]}. No commentary.\n\nTurns:\n{turns}')

TURN_BLOCK = 'id: {turn}\nTurn date: {date}\nSpeaker: {speaker}\nSource: {text}\n'


def norm(x):
    return re.sub(r'\s+', ' ', (x or '').lower()).strip(' .,')


def json_span(txt, opens, closes):
    if not txt:
        return None
    lo, hi = txt.find(opens), txt.rfind(closes)
    if lo < 0 or hi <= lo:
        return None
    return txt[lo:hi + 1]


def parse_array(txt):
    span = json_span(txt, '[', ']')
    if not span:
        return [], 'no-array', 1
    try:
        v = json.loads(span)
        return (v if isinstance(v, list) else []), 'json', 0
    except Exception:
        return [], 'json-error', 1


def parse_jsonl(txt):
    if not txt or not txt.strip():
        return [], 'empty', 0
    facts, bad = [], 0
    for line in txt.splitlines():
        s = line.strip().strip(',')
        if not s or s in ('```', '```json'):
            continue
        try:
            v = json.loads(s)
        except Exception:
            bad += 1
            continue
        if isinstance(v, dict):
            facts.append(v)
    return facts, ('jsonl' if not bad else 'jsonl-partial'), bad


def parse_map(txt, turn_id):
    span = json_span(txt, '{', '}')
    if not span:
        return [], 'no-object', 1
    try:
        v = json.loads(span)
    except Exception:
        return [], 'json-error', 1
    if not isinstance(v, dict):
        return [], 'not-object', 1
    got = v.get(turn_id)
    if got is None:
        for k, val in v.items():
            if k == turn_id or k.endswith(turn_id.split(':')[-1]):
                got = val
                break
    return (got if isinstance(got, list) else []), 'json', 0


def assess(facts, source, speaker):
    n = len(facts)
    src, spk = norm(source), norm(speaker)
    support = sum(1 for f in facts if norm(f.get('object', '')) in src)
    spk_ok = sum(1 for f in facts
                 if norm(f.get('speaker', '')) in (spk, 'i', 'me', 'my', 'we'))
    keys = [norm(f.get('object', '')) for f in facts]
    dup = len(keys) - len(set(k for k in keys if k))
    return {"n_facts": n,
            "supported": support,
            "speaker_ok": spk_ok,
            "duplicates": dup}


def run_single(v, log):
    rows = []
    for t in SAMPLE:
        p = (JSONL_PROMPT if v["format"] == "jsonl" else ARRAY_PROMPT)
        p = p.replace('{date}', str(t['date'])).replace('{speaker}', t['speaker']).replace('{text}', t['text'])
        r = chat(v["model"], [{"role": "user", "content": p}],
                 max_tokens=v["max_tokens"], reasoning=v["reasoning"])
        content = r.get("content") or ""
        if v["format"] == "jsonl":
            facts, status, bad = parse_jsonl(content)
        else:
            facts, status, bad = parse_array(content)
        row = {"turn": t["turn"], "status": status, "bad_lines": bad,
               "content_chars": len(content),
               "reasoning_chars": len(r.get("reasoning_content") or ""),
               "finish_reason": r.get("finish_reason"),
               "prompt_tokens": r.get("prompt_tokens"),
               "completion_tokens": r.get("completion_tokens"),
               "cost": r.get("cost_usd"), "cached": r.get("cached")}
        row.update(assess(facts, t["text"], t["speaker"]))
        rows.append(row)
        log(v["id"], row)
    return rows


def run_batch(v, log):
    turns = BATCH
    block = "".join(TURN_BLOCK.format(turn=t['turn'], date=t['date'],
                                     speaker=t['speaker'], text=t['text'])
                    for t in turns)
    p = MAP_PROMPT.replace('{turns}', block)
    r = chat(v["model"], [{"role": "user", "content": p}],
             max_tokens=v["max_tokens"], reasoning=v["reasoning"])
    content = r.get("content") or ""
    rows = []
    for t in turns:
        facts, status, bad = parse_map(content, t["turn"])
        row = {"turn": t["turn"], "status": status, "bad_lines": bad,
               "content_chars": len(content) if t is turns[0] else 0,
               "reasoning_chars": len(r.get("reasoning_content") or "") if t is turns[0] else 0,
               "finish_reason": r.get("finish_reason") if t is turns[0] else None,
               "prompt_tokens": r.get("prompt_tokens") if t is turns[0] else 0,
               "completion_tokens": r.get("completion_tokens") if t is turns[0] else 0,
               "cost": r.get("cost_usd") if t is turns[0] else 0.0,
               "cached": r.get("cached") if t is turns[0] else None}
        row.update(assess(facts, t["text"], t["speaker"]))
        rows.append(row)
    n_facts = sum(r["n_facts"] for r in rows)
    rows.append({"batch_note": "single call covers these %d turns" % len(turns)})
    log(v["id"], {"turn": "batch:%d" % len(turns), "status": rows[0]["status"],
                  "n_facts": n_facts,
                  "completion_tokens": rows[0]["completion_tokens"],
                  "finish_reason": rows[0]["finish_reason"],
                  "cost": rows[0]["cost"]})
    return rows


def summarize(rows):
    calls = [r for r in rows if "status" in r]
    n = len(calls)
    parsed = sum(1 for r in calls if r["status"] in ("json", "jsonl", "jsonl-partial") and r["n_facts"] > 0)
    return {"calls": n,
            "parse_ok": parsed,
            "empty": sum(1 for r in calls if r["n_facts"] == 0),
            "facts": sum(r["n_facts"] for r in calls),
            "supported": sum(r["supported"] for r in calls),
            "speaker_ok": sum(r["speaker_ok"] for r in calls),
            "completion_tokens": sum((r["completion_tokens"] or 0) for r in calls),
            "reasoning_chars": sum(r["reasoning_chars"] for r in calls),
            "content_chars": sum(r["content_chars"] for r in calls),
            "cost": round(sum((r["cost"] or 0.0) for r in calls), 6)}


head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                      text=True).stdout.strip()
OUT = HERE / "results" / "extraction_diagnostics.json"
start = ledger_total()["cost_usd"]
if OUT.exists():
    prev = json.load(open(OUT))
    out = {"protocol": prev.get("protocol", PROTOCOL), "head": prev.get("head", head),
           "variants": prev.get("variants", {}), "spend_prior": prev.get("spend", 0.0)}
else:
    out = {"protocol": PROTOCOL, "head": head, "variants": {}}
wanted = sys.argv[1:]
todo = [v for v in PROTOCOL["variants"] if not wanted or v["id"] in wanted]


def log(vid, row):
    print("%-22s %-14s %-10s facts=%-3s ct=%-5s %-12s $%s"
          % (vid, row.get("turn"), row.get("status"), row.get("n_facts"),
             row.get("completion_tokens"), row.get("finish_reason"),
             round(row.get("cost") or 0.0, 5)), flush=True)


def save():
    out["spend"] = round(out.get("spend_prior", 0.0) +
                         sum(vv["summary"]["cost"] for vv in out["variants"].values()), 6)
    out["partial"] = len(out["variants"]) < len(PROTOCOL["variants"])
    json.dump(out, open(OUT, "w"), indent=1)


for v in todo:
    rows = run_batch(v, log) if v["mode"] == "batch" else run_single(v, log)
    out["variants"][v["id"]] = {"config": v, "rows": rows, "summary": summarize(rows)}
    save()
    print(v["id"], json.dumps(out["variants"][v["id"]]["summary"]), flush=True)
    if out["spend"] > PROTOCOL["spend_cap_usd"]:
        print("stop: spend cap", out["spend"], flush=True)
        break
save()
print("spend", out["spend"], "partial", out["partial"])
