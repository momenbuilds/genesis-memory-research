"""final evaluation: per-session fact extraction over LoCoMo, via the guarded LLM path.

Artifact contract (one file per conversation, written atomically after every
session so a crash or budget stop never loses cached work):

  evaluation/data/facts/<sample_id>.json
    {protocol, head, conversations: {sample_id: {
        sample_id, speaker_a, speaker_b,
        sessions: {"<sample_id>-session_N": {
            session_index, session_id, date, date_formatted,
            turns: [{turn_index, dia_id, speaker, text_chars, status,
                     finish_reason, truncated, n_facts, facts: [...]}],
            n_facts, cost_usd, complete}},
        cost_usd, complete}}, spend_delta_usd}

A session is skipped on resume only when its stored record has
complete == True. Runs limited with --turns or --sessions never set it.

Extractor config is the final evaluation D1 variant that passed 5/5 parse, 25 facts,
support/speaker 1.00 in docs/proofs/results/extraction_diagnostics.json:
deepseek-v4.1-flash, array output, max_tokens 2000, reasoning "none".

Cost guard uses the *actual* ledger delta (post-call), because the
conservative _estimate_chat bound is ~5.7x the measured $0.00044/turn and
would stop a $0.18 conversation at ~$0.03 of real spend. Overshoot is
bounded by a single call. The global absolute cap is still enforced inside
src.llm.cache.reserve_within.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.llm.explabs import chat, _estimate_chat
from src.llm.cache import ledger_total

HERE = Path(__file__).resolve().parent
FACTS_DIR = HERE / "data" / "facts"
DEFAULT_LOCOMO = (ROOT.parent / "memorybench" / "data" / "benchmarks"
                  / "locomo" / "locomo10.json")

MODEL = "deepseek-v4.1-flash"
MAX_TOKENS = 2000
REASONING = "none"
MODALITIES = ("asserted", "cancelled", "hypothetical", "planned")

SCHEMA = ('{"subject":string,"predicate":string,"object":string,"speaker":string,'
          '"time":string|null,"negated":boolean,'
          '"modality":"asserted|cancelled|hypothetical|planned",'
          '"source_quote":string,"confidence":0.0-1.0}')

BASE = ('Extract every explicit, source-grounded fact from the turn. '
        'Each item: ' + SCHEMA + '.\n'
        'Rules: use the named speaker, not "I"; resolve pronouns only when '
        'unambiguous; do not invent dates; mark plans/cancelled/hypothetical; '
        'every object must appear in the source quote; no commentary.')

ARRAY_PROMPT = (BASE + '\nReturn ONLY a JSON array of items.\n'
                'Turn date: {date}\nSpeaker: {speaker}\nSource: {text}')

PROTOCOL = {
    "name": "genesis-fact-extraction-v1",
    "model": MODEL,
    "max_tokens": MAX_TOKENS,
    "reasoning": REASONING,
    "format": "array",
    "prompt_sha256": hashlib.sha256(ARRAY_PROMPT.encode()).hexdigest(),
    "fact_fields": ["subject", "predicate", "object", "speaker", "time",
                    "negated", "modality", "source_quote", "confidence"],
}

MONTHS = ["january", "february", "march", "april", "may", "june", "july",
          "august", "september", "october", "november", "december"]


def parse_locomo_date(s):
    """Port of memorybench parseLocomoDate (locomo/index.ts:21-51)."""
    m = re.search(r'(\d+):(\d+)\s*(am|pm)\s*on\s*(\d+)\s*(\w+),?\s*(\d+)', s or '', re.I)
    if not m:
        return None, None
    hour, minute, mer, day, month_name, year = m.groups()
    hour = int(hour)
    if mer.lower() == 'pm' and hour != 12:
        hour += 12
    if mer.lower() == 'am' and hour == 12:
        hour = 0
    month = next((i for i, n in enumerate(MONTHS)
                  if n.startswith(month_name.lower())), -1)
    if month < 0:
        return None, None
    dt = datetime(int(year), month + 1, int(day), hour, int(minute),
                  tzinfo=timezone.utc)
    iso = dt.strftime('%Y-%m-%dT%H:%M:%S.') + '%03dZ' % (dt.microsecond // 1000)
    h12 = hour % 12 or 12
    formatted = ("%d:%s %s on %s %s, %s"
                 % (h12, minute, 'pm' if hour >= 12 else 'am', day, month_name, year))
    return iso, formatted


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
    except Exception:
        return [], 'json-error', 1
    if not isinstance(v, list):
        return [], 'not-array', 1
    return v, 'json', 0


def _str(v, limit=400):
    if v is None:
        return ""
    return re.sub(r'\s+', ' ', str(v)).strip()[:limit]


def clean_fact(f, source, speaker):
    """Normalize one raw item; return None when it carries no object."""
    if not isinstance(f, dict):
        return None
    obj = _str(f.get('object'))
    if not obj:
        return None
    modality = norm(f.get('modality'))
    try:
        conf = float(f.get('confidence'))
    except (TypeError, ValueError):
        conf = None
    fact = {
        "subject": _str(f.get('subject')),
        "predicate": _str(f.get('predicate')),
        "object": obj,
        "speaker": _str(f.get('speaker')) or speaker,
        "time": _str(f.get('time')) or None,
        "negated": bool(f.get('negated')),
        "modality": modality if modality in MODALITIES else "asserted",
        "source_quote": _str(f.get('source_quote'), 600),
        "confidence": None if conf is None else max(0.0, min(1.0, conf)),
    }
    fact["supported"] = norm(obj) in norm(source)
    fact["speaker_ok"] = norm(fact["speaker"]) in (
        norm(speaker), 'i', 'me', 'my', 'we')
    return fact


def sessions_of(conv):
    out = []
    i = 1
    while i <= 100:
        key = "session_%d" % i
        turns = conv.get(key)
        if not isinstance(turns, list) or not turns:
            break
        iso, formatted = parse_locomo_date(conv.get(key + "_date_time"))
        out.append({"session_index": i, "session_id": key,
                    "date": iso, "date_formatted": formatted,
                    "date_raw": conv.get(key + "_date_time"), "turns": turns})
        i += 1
    return out


def build_prompt(date, speaker, text):
    return (ARRAY_PROMPT.replace('{date}', str(date))
            .replace('{speaker}', speaker)
            .replace('{text}', text))


def atomic_write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=path.name, suffix=".tmp")
    try:
        with os.fdopen(fd, 'w') as fh:
            json.dump(obj, fh, indent=1)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def turn_text(turn):
    text = turn.get("text") or ""
    caption = turn.get("blip_caption")
    if caption:
        text = "%s [shared a photo: %s]" % (text, caption)
    return text


def git_head():
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                          capture_output=True, text=True).stdout.strip()


def load_state(sample_id, head):
    path = FACTS_DIR / (sample_id + ".json")
    if path.exists():
        state = json.load(open(path))
        prev = state.get("protocol", {})
        if prev.get("name") == PROTOCOL["name"] and prev.get("prompt_sha256") == PROTOCOL["prompt_sha256"]:
            # Resume by extraction protocol, not by repository HEAD: committing
            # unrelated files must not discard cached complete sessions.
            state["head"] = head
            return path, state
    return path, {"protocol": PROTOCOL, "head": head,
                  "conversations": {}, "spend_delta_usd": 0.0}


def plan(args):
    data = json.load(open(args.locomo))
    if args.all:
        wanted = [d["sample_id"] for d in data]
    elif args.conversations:
        wanted = [s.strip() for s in args.conversations.split(",") if s.strip()]
    else:
        wanted = [data[0]["sample_id"]]
    by_id = {d["sample_id"]: d for d in data}
    missing = [s for s in wanted if s not in by_id]
    if missing:
        raise SystemExit("unknown sample_id(s): %s" % missing)
    return [by_id[s] for s in wanted]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--conversations", help="comma-separated sample_ids")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--sessions", type=int, default=0, help="max sessions per conversation")
    ap.add_argument("--turns", type=int, default=0, help="max turns per session")
    ap.add_argument("--budget-cap", type=float, default=0.50,
                    help="stop when this run's actual ledger delta reaches the cap")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--locomo", default=str(DEFAULT_LOCOMO))
    args = ap.parse_args()

    items = plan(args)
    head = git_head()
    start = ledger_total()["cost_usd"]

    if args.dry_run:
        total_turns = 0
        est = 0.0
        print("protocol %s head %s" % (PROTOCOL["name"], head[:12]))
        print("locomo %s" % args.locomo)
        for item in items:
            sessions = sessions_of(item["conversation"])
            turns = sum(len(s["turns"]) for s in sessions)
            total_turns += turns
            c_est = 0.0
            for s in sessions:
                for t in s["turns"]:
                    p = build_prompt(s["date_formatted"] or s["date_raw"],
                                     t.get("speaker") or "", turn_text(t))
                    c_est += _estimate_chat(MODEL, [{"role": "user", "content": p}],
                                            MAX_TOKENS)
            est += c_est
            print("%-8s %2d sessions %4d turns  est $%.4f" %
                  (item["sample_id"], len(sessions), turns, c_est))
        print("total %d turns  conservative est $%.4f  (measured D1 rate is"
              " ~5.7x lower: ~$%.4f)" % (total_turns, est, est / 5.7))
        return

    for item in items:
        sid = item["sample_id"]
        conv = item["conversation"]
        path, state = load_state(sid, head)
        cstate = state["conversations"].setdefault(sid, {
            "sample_id": sid,
            "speaker_a": conv.get("speaker_a"),
            "speaker_b": conv.get("speaker_b"),
            "sessions": {}, "cost_usd": 0.0, "complete": False})
        sessions = sessions_of(conv)
        if args.sessions:
            sessions = sessions[:args.sessions]
        print("%s: %d sessions, %d cached" %
              (sid, len(sessions), sum(1 for s in sessions
                                       if cstate["sessions"].get(
                                           "%s-%s" % (sid, s["session_id"]), {})
                                       .get("complete"))), flush=True)
        stopped = False
        for s in sessions:
            key = "%s-%s" % (sid, s["session_id"])
            if cstate["sessions"].get(key, {}).get("complete"):
                continue
            turns = s["turns"][:args.turns] if args.turns else s["turns"]
            rec = {"session_index": s["session_index"], "session_id": key,
                   "date": s["date"], "date_formatted": s["date_formatted"],
                   "date_raw": s["date_raw"], "turns": [],
                   "n_facts": 0, "cost_usd": 0.0,
                   "complete": not (args.turns or args.sessions)}
            for ti, t in enumerate(turns):
                if ledger_total()["cost_usd"] - start >= args.budget_cap:
                    print("stop: budget cap %.4f reached (delta %.4f)"
                          % (args.budget_cap,
                             ledger_total()["cost_usd"] - start), flush=True)
                    stopped = True
                    break
                text = turn_text(t)
                speaker = t.get("speaker") or ""
                p = build_prompt(s["date_formatted"] or s["date_raw"], speaker, text)
                r = chat(MODEL, [{"role": "user", "content": p}],
                         max_tokens=MAX_TOKENS, reasoning=REASONING)
                raw, status, _bad = parse_array(r.get("content") or "")
                facts, dropped = [], 0
                for f in raw:
                    c = clean_fact(f, text, speaker)
                    if c is None:
                        dropped += 1
                    else:
                        c["sessionId"] = key
                        c["turnIndex"] = ti
                        c["dia_id"] = t.get("dia_id")
                        facts.append(c)
                rec["turns"].append({
                    "turn_index": ti, "dia_id": t.get("dia_id"),
                    "speaker": speaker, "text_chars": len(text),
                    "status": status, "dropped": dropped,
                    "finish_reason": r.get("finish_reason"),
                    "truncated": r.get("finish_reason") == "length",
                    "n_facts": len(facts), "facts": facts})
                rec["n_facts"] += len(facts)
                rec["cost_usd"] = round(rec["cost_usd"] + (r.get("cost_usd") or 0.0), 8)
                print("  %s t%-3d %-9s facts=%-2d ct=%-5s %s $%.5f%s"
                      % (key, ti, status, len(facts), r.get("completion_tokens"),
                         r.get("finish_reason"), r.get("cost_usd") or 0.0,
                         " cached" if r.get("cached") else ""), flush=True)
            cstate["sessions"][key] = rec
            cstate["cost_usd"] = round(cstate["cost_usd"] + rec["cost_usd"], 8)
            cstate["complete"] = all(
                cstate["sessions"].get("%s-%s" % (sid, x["session_id"]), {})
                .get("complete") for x in sessions_of(conv))
            state["spend_delta_usd"] = round(ledger_total()["cost_usd"] - start, 8)
            atomic_write(path, state)
            print("  saved %s facts=%d $%.5f" % (key, rec["n_facts"], rec["cost_usd"]),
                  flush=True)
            if stopped:
                break
        print("%s done: sessions=%d facts=%d cost=$%.5f complete=%s"
              % (sid, len(cstate["sessions"]),
                 sum(r["n_facts"] for r in cstate["sessions"].values()),
                 cstate["cost_usd"], cstate["complete"]), flush=True)
        if stopped:
            break
    print("ledger delta %.6f" % (ledger_total()["cost_usd"] - start))


if __name__ == "__main__":
    main()
