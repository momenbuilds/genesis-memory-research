"""Budget enforcement after context reconstruction."""
def words(s): return len(str(s).split())

def fit_turns(turns, budget):
    """Take turns in given order; never exceed budget on rendered text."""
    out, used = [], 0
    for t in turns:
        text = t.get("render") or t.get("text") or ""
        n = words(text)
        if used + n > budget:
            continue
        out.append(t); used += n
    return out, used

def sentence_parents(sentences, budget):
    """Ranked sentences -> unique parent turns, enforcing the budget on parent text."""
    out, seen, used = [], set(), 0
    for s in sentences:
        p = s["parent"]
        pid = p.get("id") or id(p)
        if pid in seen:
            continue
        n = words(p.get("render") or p.get("text") or "")
        if used + n > budget:
            continue
        seen.add(pid); out.append(p); used += n
    return out, used
