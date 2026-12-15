"""An explicit event schema. Rows are (key, revision, value, source)."""
def execute(keys,rows,threshold,closed):
    if not closed:return None,None,{}
    if any(k not in keys or v not in range(5) for k,t,v,s in rows):raise ValueError
    latest={}
    for k,t,v,s in rows:
        if k not in latest or t>latest[k][0]:latest[k]=(t,{})
        if t==latest[k][0]:latest[k][1].setdefault(v,[]).append(s)
    low=high=0
    trace={}
    for k in keys:
        t,values=latest.get(k,(None,{}))
        resolved=len(values)==1
        trace[k]=dict(revision=t,values=values,status='known' if resolved else 'disputed' if values else 'missing')
        low+=min(values) if resolved else 0
        high+=max(values) if resolved else 4
    return (True if low>=threshold else False if high<threshold else None),(low,high),trace
