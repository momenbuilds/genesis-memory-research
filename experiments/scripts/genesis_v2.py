"""Genesis v2 end-to-end: certified adaptive memory on a temporal-fact task.

A controlled world whose facts change over time (updates + contradictions) plus
irrelevant distractors. Binary questions about the *current* state. Compares
  * genesis: per-memory Jev votes -> fixed-share filter -> exact certificate
  * full:    Jev answers the claim given all memories
  * top-k:   Jev answers given the k most recent memories
against the known ground truth, and measures memories read (genesis) and
certificate coverage/violations.
"""
import json, subprocess, platform
from src.llm.client import batch_noul, noul
from src.llm.genesis_v2 import certified_answer, decide_backward
from src.memory.filter import emit


# --- controlled world (time, memory text). oldest -> newest ---
MEMORIES = [
    (1, "Alice moved to New York last spring."),
    (2, "Alice started working as a software engineer."),
    (3, "Alice is leading Project Alpha."),
    (4, "Alice's team has five members."),
    (5, "Alice moved to Boston in the fall."),
    (6, "Alice's team grew to twelve members."),
    (7, "Alice was promoted to engineering manager."),
    (8, "Alice switched to Project Beta."),
    (9, "Alice moved to Seattle this year."),
    (10, "Alice got married last month."),
    (11, "Alice likes hiking on weekends."),          # stable, irrelevant to facts
    (12, "Alice owns a cat named Miso."),            # stable irrelevant
    (13, "Alice's favorite coffee is espresso."),    # stable irrelevant
    (14, "Alice prefers the window seat on flights."),  # stable irrelevant
]

# --- questions (claim, current truth bool) ---
QUESTIONS = [
    ("Alice currently lives in New York", False),
    ("Alice currently lives in Boston", False),
    ("Alice currently lives in Seattle", True),
    ("Alice currently works as a software engineer", False),
    ("Alice currently works as an engineering manager", True),
    ("Alice is currently leading Project Alpha", False),
    ("Alice is currently working on Project Beta", True),
    ("Alice's team currently has five members", False),
    ("Alice's team currently has twelve members", True),
    ("Alice is currently married", True),
    ("Alice is currently unmarried", False),
    ("Alice currently owns a cat", True),
]


def run_question(memories, claim, truth, k=6, reset=4):
    mem_texts = [m for _, m in memories]
    rec = {}


    # genesis: retrieve -> vote -> filter -> certificate
    decision, read, escalated, votes, nrel, u1 = certified_answer(
        mem_texts, claim, k=k, reset=reset)
    rec['genesis_correct'] = int(decision == truth)
    rec['genesis_read'] = read
    rec['genesis_escalated'] = int(escalated)
    rec['genesis_n_rel'] = nrel
    rec['genesis_n_mem'] = len(mem_texts)

    # full context
    p, u2 = noul("Memories (oldest to newest):\n" + "\n".join(f"- {m}" for m in mem_texts),
                 f"Given all these memories, is it currently true that: {claim}")
    rec['full_correct'] = int(((p or 0.5) >= 0.5) == truth)

    # top-k most recent
    p, u3 = noul("Memories (most recent):\n" + "\n".join(f"- {m}" for m in mem_texts[-k:]),
                 f"Given these recent memories, is it currently true that: {claim}")
    rec['topk_correct'] = int(((p or 0.5) >= 0.5) == truth)

    # top-k smaller
    p, u4 = noul("Memories (most recent):\n" + "\n".join(f"- {m}" for m in mem_texts[-3:]),
                 f"Given these recent memories, is it currently true that: {claim}")
    rec['top3_correct'] = int(((p or 0.5) >= 0.5) == truth)

    return rec


if __name__ == '__main__':
    info = dict(commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'],
                 text=True).strip(), python=platform.python_version(),
                 study='genesis-v2')
    import sys
    reset = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    info['reset'] = reset
    rows = []
    for claim, truth in QUESTIONS:
        r = run_question(MEMORIES, claim, truth, reset=reset)
        r.update(info, claim=claim, truth=truth)
        rows.append(r)
        print(json.dumps(r), flush=True)
    # aggregate
    import statistics
    n = len(rows)
    print("=== aggregate (n=%d, reset=%d) ===" % (n, reset))
    print("genesis acc: %.3f" % (sum(r['genesis_correct'] for r in rows) / n))
    print("full    acc: %.3f" % (sum(r['full_correct'] for r in rows) / n))
    print("top5    acc: %.3f" % (sum(r['topk_correct'] for r in rows) / n))
    print("top3    acc: %.3f" % (sum(r['top3_correct'] for r in rows) / n))
    print("genesis mean read: %.2f of %d retrieved, %d total" % (
        statistics.mean(r['genesis_read'] for r in rows),
        statistics.mean(r['genesis_n_rel'] for r in rows), len(MEMORIES)))
    print("genesis escalated: %.2f" % (
        statistics.mean(r['genesis_escalated'] for r in rows)))
    with open('results/raw/genesis_v2.jsonl', 'w') as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
