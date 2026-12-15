"""Official-style LongMemEval judge evaluation (LLM judge, yes/no).

Replicates the prompt templates from LongMemEval src/evaluation/evaluate_qa.py
and uses a judge model via its own endpoint. Recorded as an *independent*
reproduction with a different judge model (not the official gpt-4o), with
per-question-type accuracy. Hypotheses are read from lmeval_<split>.jsonl.
"""
import json
import os
import re
import sys
from collections import defaultdict
from src.llm import explabs

ROOT = ("/Users/momen/Desktop/CODE/SaaS Development/research/memory"
        "/LongMemEval/data/longmemeval_s_cleaned.json")
JUDGE = os.environ.get("JUDGE_MODEL", "deepseek-v4.1-flash")

T_CHOICE = ("I will give you a question, a correct answer, and a response from a "
            "model. Please answer yes if the response contains the correct answer. "
            "Otherwise, answer no. If the response is equivalent to the correct "
            "answer or contains all the intermediate steps to get the correct "
            "answer, you should also answer yes. If the response only contains a "
            "subset of the information required by the answer, answer no. \n\n"
            "Question: {}\n\nCorrect Answer: {}\n\nModel Response: {}\n\n"
            "Is the model response correct? Answer yes or no only.")
T_TEMPORAL = ("I will give you a question, a correct answer, and a response from "
              "a model. Please answer yes if the response contains the correct "
              "answer. Otherwise, answer no. If the response is equivalent to the "
              "correct answer or contains all the intermediate steps to get the "
              "correct answer, you should also answer yes. If the response only "
              "contains a subset of the information required by the answer, answer "
              "no. In addition, do not penalize off-by-one errors for the number "
              "of days. If the question asks for the number of days/weeks/months, "
              "etc., and the model makes off-by-one errors (e.g., predicting 19 "
              "days when the answer is 18), the model's response is still correct. "
              "\n\nQuestion: {}\n\nCorrect Answer: {}\n\nModel Response: {}\n\n"
              "Is the model response correct? Answer yes or no only.")
T_UPDATE = ("I will give you a question, a correct answer, and a response from "
            "a model. Please answer yes if the response contains the correct "
            "answer. Otherwise, answer no. If the response contains some previous "
            "information along with an updated answer, the response should be "
            "considered as correct as long as the updated answer is the required "
            "answer.\n\nQuestion: {}\n\nCorrect Answer: {}\n\nModel Response: {}\n\n"
            "Is the model response correct? Answer yes or no only.")
T_PREF = ("I will give you a question, a rubric for desired personalized "
          "response, and a response from a model. Please answer yes if the "
          "response satisfies the desired response. Otherwise, answer no. The "
          "model does not need to reflect all the points in the rubric. The "
          "response is correct as long as it recalls and utilizes the user's "
          "personal information correctly.\n\nQuestion: {}\n\nRubric: {}\n\n"
          "Model Response: {}\n\nIs the model response correct? Answer yes or no "
          "only.")
T_ABS = ("I will give you an unanswerable question, an explanation, and a "
         "response from a model. Please answer yes if the model correctly "
         "identifies the question as unanswerable. The model could say that the "
         "information is incomplete, or some other information is given but the "
         "asked information is not.\n\nQuestion: {}\n\nExplanation: {}\n\n"
         "Model Response: {}\n\nDoes the model correctly identify the question "
         "as unanswerable? Answer yes or no only.")


def judge_prompt(qtype, q, ans, resp, abstention):
    if abstention:
        return T_ABS.format(q, ans, resp)
    if qtype in ("single-session-user", "single-session-assistant", "multi-session"):
        return T_CHOICE.format(q, ans, resp)
    if qtype == "temporal-reasoning":
        return T_TEMPORAL.format(q, ans, resp)
    if qtype == "knowledge-update":
        return T_UPDATE.format(q, ans, resp)
    if qtype == "single-session-preference":
        return T_PREF.format(q, ans, resp)
    raise NotImplementedError(qtype)


def judge(qtype, q, ans, resp, abstention):
    p = judge_prompt(qtype, q, ans, resp, abstention)
    r = explabs.chat(JUDGE, [{"role": "user", "content": p}],
                     max_tokens=8, temperature=0.0, reasoning="none")
    txt = (r.get("content") or "").strip().lower()
    return ("yes" in txt), r


if __name__ == "__main__":
    import os, threading
    from concurrent.futures import ThreadPoolExecutor
    split = sys.argv[1] if len(sys.argv) > 1 else "dev"
    hyp_path = f"results/raw/lmeval_{split}.jsonl"
    data = json.load(open(ROOT))
    by_qid = {q["question_id"]: q for q in data}
    rows = [json.loads(l) for l in open(hyp_path)]
    only = sys.argv[2] if len(sys.argv) > 2 else None
    out_path = f"results/raw/lmeval_{split}_eval.jsonl"
    done = set()
    if os.path.exists(out_path):
        for l in open(out_path):
            try:
                r = json.loads(l); done.add((r["question_id"], r["system"]))
            except Exception:
                pass
    todo = [r for r in rows if (not only or r["system"] == only)
            and (r["question_id"], r["system"]) not in done]
    lock = threading.Lock()
    f = open(out_path, "a")
    def work(r):
        qd = by_qid[r["question_id"]]
        abstention = "_abs" in r["question_id"]
        label, meta = judge(qd["question_type"], qd["question"], qd["answer"],
                            r["hypothesis"], abstention)
        rec = {"question_id": r["question_id"], "question_type": r["question_type"],
               "system": r["system"], "label": label,
               "judge": JUDGE, "judge_cost": meta.get("cost_usd")}
        with lock:
            print(json.dumps(rec), flush=True)
            f.write(json.dumps(rec) + "\n"); f.flush()
    workers = int(os.environ.get("WORKERS", "4"))
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(work, todo))
    f.close()
    allrows = [json.loads(l) for l in open(out_path)]
    acc = defaultdict(lambda: defaultdict(list))
    for r in allrows:
        if only and r["system"] != only:
            continue
        acc[r["system"]][r["question_type"]].append(1 if r["label"] else 0)
    SHORT = {'single-session-user': 'ss-user', 'single-session-assistant': 'ss-asst',
             'single-session-preference': 'ss-pref', 'multi-session': 'multi',
             'temporal-reasoning': 'temporal', 'knowledge-update': 'k-update'}
    for sysname in acc:
        allv = [v for vs in acc[sysname].values() for v in vs]
        print(f"{sysname:18s} overall={sum(allv)/len(allv):.4f} n={len(allv)} " +
              " ".join(f"{SHORT.get(t, t)}={sum(v)/len(v):.2f}" for t, v in sorted(acc[sysname].items())))
