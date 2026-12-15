"""Genesis v2: certified adaptive memory over real language.

Bridge from the fixed-share certificate to language:
  * K = 2 procedures over a binary fact ("currently TRUE" / "currently FALSE").
  * Each memory is an event: a Jev decision extracts whether the memory states
    the fact is TRUE (vote), and we feed the newest-first sequence of binary
    votes through the fixed-share filter (odds 9, reset 1/32).
  * The exact backward certificate (Proposition 1) decides how many memories
    must be read before additional (older) evidence cannot reverse the current
    belief. Zero decision violations by construction.

Only the filter/certificate carry the mathematical guarantee; Jev's extraction
is an empirical input with its own (unmodeled) error. The two are kept separate.
"""
from src.llm.client import batch_choice, embed
from src.memory.filter import transition, emit, update, predict

CRITERIA = {
    "support": "The memory states the statement is true",
    "contradict": "The memory states the statement is false",
    "irrelevant": "The memory does not mention the statement's subject",
}


def extract_votes(memories, claim, model="jev-1.14"):
    """One Jev call: per-memory 3-way {support, contradict, irrelevant}."""
    questions = {str(i): f"Memory: \"{m}\" How does this memory relate to the statement?"
                 for i, m in enumerate(memories)}
    probs, usage = batch_choice(claim, questions, CRITERIA, model)
    # vote: +1 support, -1 contradict, 0 irrelevant (use argmax)
    votes = {}
    for i, p in probs.items():
        if not p:
            votes[int(i)] = 0
        else:
            votes[int(i)] = {"support": 1, "contradict": -1,
                             "irrelevant": 0}[max(p, key=p.get)]
    return votes, usage


def retrieve(memories, claim, k, model="qwen3-embedding-8b"):
    """Dense retrieval: rank memories by cosine similarity to the claim,
    return the indices (in original/temporal order) of the top-k relevant."""
    vecs, _ = embed([claim] + list(memories), model)
    c, mv = vecs[0], vecs[1:]
    def dot(a, b):
        return sum(x * y for x, y in zip(a, b))
    def norm(a):
        return sum(x * x for x in a) ** 0.5
    cn = norm(c)
    sims = [dot(c, v) / (cn * norm(v) or 1) for v in mv]
    ranked = sorted(range(len(memories)), key=lambda i: -sims[i])
    return sorted(ranked[:k])


def certified_answer(memories, claim, model="jev-1.14", reset=32, k=None,
                     embed_model="qwen3-embedding-8b"):
    """Retrieve relevant memories, vote (3-way), filter, certify.

    Returns (decision, memories_read, escalated, votes, n_relevant, usage).
    K=2 procedures: index 0 = "fact TRUE", index 1 = "fact FALSE".
    support -> (9,1), contradict -> (1,9), irrelevant -> (1,1).
    """
    if k is None:
        k = max(1, len(memories) // 2)
    relevant = retrieve(memories, claim, k, embed_model)
    rel_mem = [memories[i] for i in relevant]
    votes, usage = extract_votes(rel_mem, claim, model)

    def emission(v):
        if v == 1:
            return (9, 1)
        if v == -1:
            return (1, 9)
        return (1, 1)

    # keep temporal order within the relevant set
    log2 = [emission(votes.get(idx)) for idx in range(len(rel_mem))]
    decision, read = decide_backward(log2, (1, 0), reset)
    escalated = read == len(log2)
    return decision, read, escalated, votes, len(rel_mem), usage


def decide_backward(log, votes, reset=32):
    d = [2 * b - 1 for b in votes]
    size = len(log)
    for used in range(size):
        d = transition(d, reset)
        if min(d) >= 0:
            return 1, used
        if max(d) < 0:
            return 0, used
        row = log[size - used - 1]
        d = [v * l for v, l in zip(d, row)]
    return int(sum(d) >= 0), size


def full_context_answer(memories, claim, model="jev-1.14"):
    """Baseline: Jev answers the claim directly given all memories as state."""
    state = "Memories (oldest to newest):\n" + "\n".join(
        f"- {m}" for m in memories)
    from src.llm.client import noul
    p, usage = noul(state, f"Given the memories, is it currently true that: {claim}",
                    model)
    return (1 if (p or 0.5) >= 0.5 else 0), usage


def topk_answer(memories, claim, k, model="jev-1.14"):
    from src.llm.client import noul
    state = "Memories (most recent):\n" + "\n".join(f"- {m}" for m in memories[-k:])
    p, usage = noul(state, f"Given the memories, is it currently true that: {claim}",
                    model)
    return (1 if (p or 0.5) >= 0.5 else 0), usage
