"""Phase 9: multi-hop reasoning diagnostics on the MemoryBench dev 20 (conv-26 q0-q19).

Arms (same reader, LoCoMo answer prompt, same judge, same retrieved evidence):
  full      : the 30 retrieved turns, compact rendering (replicates genesis_c)
  gold      : ONLY the annotated supporting evidence turns (oracle, diagnostics only)
  two_pass  : pass1 extract relevant statements -> pass2 answer from the list
  ledger    : pass1 decompose into requirements -> pass2 fill {value, evidence, found}
              per requirement -> pass3 answer from the ledger
  ledger_det: like ledger, but for enumeration questions take the deterministic union
              of extracted values (and count for "how many") as the final answer.
Caches every response; uses EXPERIENTIAL LABS only; budget guard applied.
"""
import json, os, re, sys
from src.llm import explabs as api

ROOT = "/Users/momen/Desktop/CODE/SaaS Development/research/memory"
DATA = json.load(open(f"{ROOT}/memorybench/data/benchmarks/locomo/locomo10.json"))
REPORT = json.load(open(f"{ROOT}/memorybench/data/runs/mb-genesis-20/report.json"))
MODEL = "deepseek-v4.1-flash-1214-uncensored"
JUDGE = "deepseek-v4.1-flash"
api.BUDGET_USD = 4.70
ITEMS = {q["sample_id"]: q for q in DATA}["conv-26"]

ANSWER_PROMPT = (
    "\n    You are an intelligent memory assistant tasked with retrieving accurate information from conversation memories.\n\n"
    "    # CONTEXT:\n    You have access to memories from a conversation. These memories contain\n    timestamped information that may be relevant to answering the question.\n\n"
    "    # INSTRUCTIONS:\n    1. Carefully analyze all provided memories\n    2. Pay special attention to the timestamps to determine the answer\n"
    "    3. If the question asks about a specific event or fact, look for direct evidence in the memories\n"
    "    4. If the memories contain contradictory information, prioritize the most recent memory\n"
    "    5. If there is a question about time references (like \"last year\", \"two months ago\", etc.), \n       calculate the actual date based on the memory timestamp. For example, if a memory from \n       4 May 2022 mentions \"went to India last year,\" then the trip occurred in 2021.\n"
    "    6. Always convert relative time references to specific dates, months, or years. For example, \n       convert \"last year\" to \"2022\" or \"two months ago\" to \"March 2023\" based on the memory \n       timestamp. Ignore the reference while answering the question.\n"
    "    7. Focus only on the content of the memories. Do not confuse character \n       names mentioned in memories with the actual users who created those memories.\n"
    "    8. The answer should be less than 5-6 words.\n\n"
    "    # APPROACH (Think step by step):\n    1. First, examine all memories that contain information related to the question\n"
    "    2. Examine the timestamps and content of these memories carefully\n"
    "    3. Look for explicit mentions of dates, times, locations, or events that answer the question\n"
    "    4. If the answer requires calculation (e.g., converting relative time references), show your work\n"
    "    5. Formulate a precise, concise answer based solely on the evidence in the memories\n"
    "    6. Double-check that your answer directly addresses the question asked\n"
    "    7. Ensure your final answer is specific and avoids vague time references\n\n"
    "    Memories:\n\n    {{memories}}\n\n    Question: {{question}}\n    Answer:\n    "
)
ACCURACY_PROMPT = (
    "\nYour task is to label an answer to a question as ’CORRECT’ or ’WRONG’. You will be given the following data:\n"
    "    (1) a question (posed by one user to another user),\n    (2) a ’gold’ (ground truth) answer,\n    (3) a generated answer\n"
    "which you will score as CORRECT/WRONG.\n\nThe point of the question is to ask about something one user should know about the other user based on their prior conversations.\n"
    "The gold answer will usually be a concise and short answer that includes the referenced topic, for example:\n"
    "Question: Do you remember what I got the last time I went to Hawaii?\nGold answer: A shell necklace\n"
    "The generated answer might be much longer, but you should be generous with your grading - as long as it touches on the same topic as the gold answer, it should be counted as CORRECT. \n\n"
    "For time related questions, the gold answer will be a specific date, month, year, etc. The generated answer might be much longer or use relative time references (like \"last Tuesday\" or \"next month\"), but you should be generous with your grading - as long as it refers to the same date or time period as the gold answer, it should be counted as CORRECT. Even if the format differs (e.g., \"May 7th\" vs \"7 May\"), consider it CORRECT if it's the same date.\n\n"
    "Now it's time for the real question:\nQuestion: {question}\nGold answer: {gold_answer}\nGenerated answer: {generated_answer}\n\n"
    "First, provide a short (one sentence) explanation of your reasoning, then finish with CORRECT or WRONG. \n"
    "Do NOT include both CORRECT and WRONG in your response, or it will break the evaluation script.\n\nJust return the label CORRECT or WRONG in a json format with the key as \"label\".\n"
)


def chat(prompt, n=256, model=MODEL, reasoning="none"):
    r = api.chat(model, [{"role": "user", "content": prompt}], max_tokens=n,
                 temperature=0.0, reasoning=reasoning)
    return (r.get("content") or "").strip(), r


def session_date(conv, n):
    raw = conv.get(f"session_{n}_date_time", "")
    m = re.search(r"(\d+)\s+(\w+),?\s*(\d{4})", raw)
    if not m:
        return ""
    months = ["January","February","March","April","May","June","July","August","September","October","November","December"]
    mm = next((i+1 for i,x in enumerate(months) if x.lower().startswith(m.group(2).lower())), 1)
    return f"{m.group(3)}-{mm:02d}-{int(m.group(1)):02d}"


def gold_context(qa):
    conv = ITEMS["conversation"]
    lines = []
    for ev in (qa.get("evidence") or []):
        m = re.match(r"D(\d+):(\d+)", str(ev))
        if not m:
            continue
        sess, dia = int(m.group(1)), int(m.group(2))
        msgs = conv.get(f"session_{sess}", [])
        for x in msgs:
            if x.get("dia_id") == f"D{sess}:{dia}":
                lines.append(f"[{session_date(conv, sess)}] {x.get('speaker','')}: {x.get('text','')}")
    # dedupe keeping order
    out, seen = [], set()
    for l in lines:
        if l not in seen:
            seen.add(l); out.append(l)
    return "\n".join(out)


def answer_from(q, ctx):
    a, _ = chat(ANSWER_PROMPT.replace("{{memories}}", ctx).replace("{{question}}", q), 256)
    return a


def judge(q, gold, hyp):
    j, _ = chat(ACCURACY_PROMPT.replace("{question}", q).replace("{gold_answer}", str(gold)).replace("{generated_answer}", hyp), 64, model=JUDGE)
    m = re.search(r'"label"\s*:\s*"(CORRECT|WRONG)"', j)
    if m:
        return m.group(1) == "CORRECT", j
    return ("CORRECT" in j.upper() and "WRONG" not in j.upper()), j


def two_pass(q, ctx):
    p = ("Read the conversation excerpts and list every concrete statement that is relevant to answering the question. "
         "One short standalone statement per line; copy names, numbers and dates exactly. Do not answer the question yet.\n\n"
         f"Question: {q}\n\nExcerpts:\n{ctx}\n\nRelevant statements:")
    facts, _ = chat(p, 400)
    a = answer_from(q, facts)
    return a, facts


def decompose(q):
    p = ("A question about a conversation requires several pieces of information. Break it into the distinct information "
         "requirements (sub-questions) whose answers together determine the final answer. If the question asks to list, count or "
         "compare items, state the required enumeration explicitly. Return ONLY a JSON array of 2-4 short strings.\n\n"
         f"Question: {q}")
    t, _ = chat(p, 300)
    m = re.search(r"\[.*\]", t, re.S)
    try:
        reqs = json.loads(m.group(0)) if m else []
    except Exception:
        reqs = []
    return [str(x) for x in reqs][:4]


def fill_ledger(q, reqs, ctx):
    p = ("For each information requirement, find the answer in the conversation excerpts. Reply ONLY with a JSON array, one object "
         "per requirement: {\"requirement\": ..., \"value\": <short value, list of items, or \"MISSING\">, \"evidence\": <one exact quote>, \"found\": true/false}.\n\n"
         f"Question: {q}\nRequirements: {json.dumps(reqs)}\n\nExcerpts:\n{ctx}\n\nJSON:")
    t, _ = chat(p, 700)
    m = re.search(r"\[.*\]", t, re.S)
    try:
        led = json.loads(m.group(0)) if m else []
    except Exception:
        led = []
    return led


def render_ledger(led):
    lines = []
    for x in led:
        if not isinstance(x, dict):
            continue
        lines.append(f"- Requirement: {x.get('requirement','')} | Value: {x.get('value','')} | Evidence: \"{str(x.get('evidence',''))[:200]}\" | found={x.get('found')}")
    return "\n".join(lines)


def det_union(q, led):
    """Deterministic combination for enumeration/count questions: union of list values."""
    vals = []
    for x in led:
        if not isinstance(x, dict):
            continue
        v = x.get("value")
        if isinstance(v, list):
            vals += [str(y).strip() for y in v if str(y).strip()]
        elif isinstance(v, str) and v.strip() and v.strip().upper() != "MISSING":
            for part in re.split(r"[;,]", v):
                if part.strip() and len(part.strip()) < 60:
                    vals.append(part.strip())
    # dedupe case-insensitively preserving order
    seen, out = set(), []
    for v in vals:
        k = v.lower()
        if k not in seen:
            seen.add(k); out.append(v)
    ql = q.lower()
    if "how many" in ql or "how much" in ql:
        return str(len(out)) + (" (" + ", ".join(out) + ")" if out else "")
    if out:
        return ", ".join(out)
    return None


def run_question(qi, qa):
    q = qa["question"]; gold = qa.get("answer", "")
    qid = f"conv-26-q{qi}"
    ev = next((e for e in REPORT.get("evaluations", []) if e.get("questionId") == qid), None)
    sr = (ev or {}).get("searchResults") or []
    full_ctx = "\n".join(r.get("content", "") for r in sr)
    gctx = gold_context(qa)
    row = {"question_id": qid, "index": qi, "type": qa.get("category"), "question": q, "gold": gold, "arms": {}}
    def rec(arm, hyp, extra=None):
        ok, jreason = judge(q, gold, hyp)
        row["arms"][arm] = {"hypothesis": hyp[:300], "correct": int(ok)}
        print(f"{qid} [{arm}] {'OK' if ok else 'xx'} :: {hyp[:80]!r}", flush=True)
    rec("full", answer_from(q, full_ctx))
    rec("gold", answer_from(q, gctx))
    tp_hyp, facts = two_pass(q, full_ctx)
    rec("two_pass", tp_hyp)
    reqs = decompose(q)
    led = fill_ledger(q, reqs, full_ctx)
    lctx = render_ledger(led)
    rec("ledger", answer_from(q, lctx))
    du = det_union(q, led)
    if du:
        rec("ledger_det", du)
        row["arms"]["ledger_det"]["reqs"] = reqs
    row["ledger"] = led
    row["reqs"] = reqs
    return row


if __name__ == "__main__":
    # dev 20 = conv-26 q0..q19; limit optional via argv[1]
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    out_path = "phase9/reason_diag.jsonl"
    done = set()
    if os.path.exists(out_path):
        for l in open(out_path):
            try: done.add(json.loads(l)["index"])
            except Exception: pass
    f = open(out_path, "a")
    for qi in range(n):
        if qi in done: continue
        qa = ITEMS["qa"][qi]
        row = run_question(qi, qa)
        f.write(json.dumps(row) + "\n"); f.flush()
    f.close()
    print("done")
