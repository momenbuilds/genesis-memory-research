"""Phase-14 diagnostics: local bge-base reader accuracy and stronger-reader oracle."""
import json, os, re, sys, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from src.llm.explabs import chat  # noqa: E402
from src.llm.cache import ledger_total  # noqa: E402

ANSWER = '''\n    You are an intelligent memory assistant tasked with retrieving accurate information from conversation memories.\n\n    # CONTEXT:\n    You have access to memories from a conversation. These memories contain\n    timestamped information that may be relevant to answering the question.\n\n    # INSTRUCTIONS:\n    1. Carefully analyze all provided memories\n    2. Pay special attention to the timestamps to determine the answer\n    3. If the question asks about a specific event or fact, look for direct evidence in the memories\n    4. If the memories contain contradictory information, prioritize the most recent memory\n    5. If there is a question about time references (like "last year", "two months ago", etc.), \n       calculate the actual date based on the memory timestamp. For example, if a memory from \n       4 May 2022 mentions "went to India last year," then the trip occurred in 2021.\n    6. Always convert relative time references to specific dates, months, or years. For example, \n       convert "last year" to "2022" or "two months ago" to "March 2023" based on the memory \n       timestamp. Ignore the reference while answering the question.\n    7. Focus only on the content of the memories. Do not confuse character \n       names mentioned in memories with the actual users who created those memories.\n    8. The answer should be less than 5-6 words.\n\n    # APPROACH (Think step by step):\n    1. First, examine all memories that contain information related to the question\n    2. Examine the timestamps and content of these memories carefully\n    3. Look for explicit mentions of dates, times, locations, or events that answer the question\n    4. If the answer requires calculation (e.g., converting relative time references), show your work\n    5. Formulate a precise, concise answer based solely on the evidence in the memories\n    6. Double-check that your answer directly addresses the question asked\n    7. Ensure your final answer is specific and avoids vague time references\n\n    Memories:\n\n    {memories}\n\n    Question: {question}\n    Answer:\n    '''
JUDGE = '''\nYour task is to label an answer to a question as ’CORRECT’ or ’WRONG’. You will be given the following data:\n    (1) a question (posed by one user to another user), \n    (2) a ’gold’ (ground truth) answer, \n    (3) a generated answer\nwhich you will score as CORRECT/WRONG.\n\nThe point of the question is to ask about something one user should know about the other user based on their prior conversations.\nThe gold answer will usually be a concise and short answer that includes the referenced topic, for example:\nQuestion: Do you remember what I got the last time I went to Hawaii?\nGold answer: A shell necklace\nThe generated answer might be much longer, but you should be generous with your grading - as long as it touches on the same topic as the gold answer, it should be counted as CORRECT. \n\nFor time related questions, the gold answer will be a specific date, month, year, etc. The generated answer might be much longer or use relative time references (like "last Tuesday" or "next month"), but you should be generous with your grading - as long as it refers to the same date or time period as the gold answer, it should be counted as CORRECT. Even if the format differs (e.g., "May 7th" vs "7 May"), consider it CORRECT if it\'s the same date.\n\nNow it\'s time for the real question:\nQuestion: {question}\nGold answer: {gold}\nGenerated answer: {hyp}\n\nFirst, provide a short (one sentence) explanation of your reasoning, then finish with CORRECT or WRONG. \nDo NOT include both CORRECT and WRONG in your response, or it will break the evaluation script.\n\nJust return the label CORRECT or WRONG in a json format with the key as "label".\n'''


def answer(model, question, context):
    p = ANSWER.replace("{memories}", context).replace("{question}", question)
    return chat(model, [{"role": "user", "content": p}], max_tokens=2048)


def judge(question, gold, hyp):
    p = JUDGE.replace("{question}", question).replace("{gold}", str(gold)).replace("{hyp}", hyp or "")
    r = chat("deepseek-v4.1-flash", [{"role": "user", "content": p}], max_tokens=768)
    txt = (r.get("content") or "").upper()
    m = re.search(r'"?LABEL"?\s*[:=]\s*"?(CORRECT|WRONG)', txt)
    if m:
        return m.group(1) == "CORRECT"
    has_c, has_w = "CORRECT" in txt, "WRONG" in txt
    if has_c and not has_w:
        return True
    if has_w and not has_c:
        return False
    return False


def main():
    report = json.load(open(ROOT.parent / "memorybench/data/runs/mb-dev-genesis7-dev1/report.json"))
    ev = {e["questionId"]: e for e in report["evaluations"]}
    qids = [f"conv-41-q{i}" for i in range(20)]
    data = json.load(open(ROOT / "phase13/data/locomo10.original.json"))
    item = json.load(open(ROOT / "phase13/data/conv-41_dev60.json"))[0]
    conv = item["conversation"]
    def date(s):
        m = re.search(r"(\d+)\s+(\w+),?\s*(\d{4})", conv.get(f"session_{s}_date_time", ""))
        if not m: return ""
        months = ["january","february","march","april","may","june","july","august","september","october","november","december"]
        mm = next((i+1 for i,x in enumerate(months) if x.startswith(m.group(2).lower())), 1)
        return f"{m.group(3)}-{mm:02d}-{int(m.group(1)):02d}"
    turns = {}
    for s in range(1, 60):
        for j, m in enumerate(conv.get(f"session_{s}") or []):
            turns[(s, j)] = f"[{date(s)}] {m.get('speaker')}: {m.get('text','')}"
    out = {"reader_conditions": [], "local_embedding": None}
    start = ledger_total()["cost_usd"]
    for model in ["deepseek-v4.1-flash-1214-uncensored", "claude-haiku-5.5"]:
        for cond in ["actual", "oracle"]:
            res = []
            for qid in qids:
                e = ev[qid]
                if cond == "actual":
                    ctx = "\n".join(str(x.get("content", "")) for x in e["searchResults"])
                else:
                    gold = []
                    for evid in (e.get("evidence") or []):
                        pass
                    # evidence is in the dataset question, not the report; use index
                    qi = int(qid.rsplit("q", 1)[1])
                    raw = item["qa"][qi]
                    gold = []
                    for evid in (raw.get("evidence") or []):
                        m = re.match(r"D(\d+):(\d+)", evid)
                        if m:
                            t = turns.get((int(m.group(1)), int(m.group(2)) - 1))
                            if t: gold.append(t)
                    ctx = "\n".join(gold)
                a = answer(model, e["question"], ctx)
                ok = judge(e["question"], e["groundTruth"], a.get("content") or "")
                res.append({"qid": qid, "correct": ok, "answer": a.get("content"), "ctx_chars": len(ctx)})
            acc = sum(x["correct"] for x in res)
            out["reader_conditions"].append({"model": model, "condition": cond, "correct": acc, "n": len(res), "rows": res})
            print(model, cond, acc, "/", len(res), "ledger", round(ledger_total()["cost_usd"], 4), flush=True)
            if cond == "oracle":
                for row in res[:2]:
                    print("  sample", row["qid"], row["ctx_chars"], repr(row["answer"])[:80])
    # local bge-base reader validation on all 60 conv-41 dev questions
    sys.path.insert(0, str(ROOT / "phase12"))
    from local_embedding import LocalEmbedder, MODELS
    proto = json.load(open(ROOT / "phase13/dev_protocol.json"))
    qs = item["qa"]
    emb = LocalEmbedder(MODELS["bge-base-en-v1.5"], pooling="mean")
    texts = [turns.get((s, j), "") for (s, j) in sorted(turns)]
    keys = sorted(turns)
    T = emb.embed(texts, prefix="")
    Q = emb.embed([q["question"] for q in qs], prefix="Represent this sentence for searching relevant passages: ")
    local = []
    for q, qv in zip(qs, Q):
        order = np.argsort(-(T @ qv))[:20]
        ctx = "\n".join(texts[i] for i in order if texts[i])
        a = answer("deepseek-v4.1-flash-1214-uncensored", q["question"], ctx)
        ok = judge(q["question"], q.get("answer",""), a.get("content") or "")
        local.append({"question": q["question"], "correct": ok, "answer": a.get("content"), "ctx_chars": len(ctx)})
    out["local_embedding"] = {"encoder": "bge-base-en-v1.5", "correct": sum(x["correct"] for x in local), "n": len(local), "rows": local}
    print("local bge-base", sum(x["correct"] for x in local), "/", len(local), "ledger", round(ledger_total()["cost_usd"], 4), flush=True)
    out["spend_usd"] = round(ledger_total()["cost_usd"] - start, 4)
    json.dump(out, open(HERE / "results" / "diagnostics.json", "w"), indent=1)
    print("spend", out["spend_usd"])

if __name__ == "__main__":
    main()
