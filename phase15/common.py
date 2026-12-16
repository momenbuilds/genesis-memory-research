import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "phase14/data/locomo_dev48.json"
MONTHS = ["january","february","march","april","may","june","july","august","september","october","november","december"]

def session_date(conv, s):
    m = re.search(r"(\d+):(\d+)\s*(am|pm)\s*on\s*(\d+)\s*(\w+),?\s*(\d+)", conv.get(f"session_{s}_date_time", ""), re.I)
    if not m: return None
    h, mi, ap, d, mo, y = int(m.group(1)), int(m.group(2)), m.group(3).lower(), int(m.group(4)), m.group(5), int(m.group(6))
    if ap == "pm" and h != 12: h += 12
    if ap == "am" and h == 12: h = 0
    mm = next((i + 1 for i, n in enumerate(MONTHS) if n.startswith(mo.lower())), 1)
    return f"{y:04d}-{mm:02d}-{d:02d}T{h:02d}:{mi:02d}:00.000Z"

def load_convs():
    return json.load(open(DATA))

def turns_for(conv):
    out = []
    sid = conv["sample_id"]; c = conv["conversation"]
    for s in range(1, 80):
        for j, m in enumerate(c.get(f"session_{s}") or []):
            date = session_date(c, s) or "unknown date"
            out.append({"id": f"{sid}:{s}:{j}", "session": s, "idx": j, "date": date,
                        "speaker": m.get("speaker", ""), "text": m.get("text", ""),
                        "render": f"[{date}] {m.get('speaker')}: {m.get('text','')}"})
    return out

def sentences(turn):
    parts = re.split(r"(?<=[.!?])\s+", turn["text"])
    return [p.strip() for p in parts if len(p.strip()) > 8]

def clauses(turn):
    parts = re.split(r"(?<=[.!?])\s+|;|,\s+(?:and|but|so|because|which|who)\s+", turn["text"])
    return [p.strip(" .") for p in parts if len(p.strip()) > 10]
