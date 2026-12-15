from phase6.common import api,p,D,ThreadPoolExecutor,lock
from phase6.closed import test
import json,re,subprocess
def probe(seed):
    x=test(seed)
    msg=('The complete event IDs are 0 through 4. Rows are [event ID, revision, quantity, source ID]. '
         'Use only the greatest revision per event. Ignore duplicate copies. If distinct quantities conflict at that revision, '
         'or no row exists, the event can have any integer quantity 0 through 4 independently. '
         'Add all five current event quantities. Is the sum at least '+str(x['threshold'])+'? '
         'Use YES if always, NO if never, UNKNOWN if both outcomes possible. Check the rows carefully. '
         'End with a line FINAL followed by a space and the label. Rows '+json.dumps(x['rows']))
    res=api.chat(p.READER,[dict(role='user',content=msg)],max_tokens=512,temperature=0.0,reasoning='none')
    m=re.search(r'FINAL\s+(YES|NO|UNKNOWN)\s*$',(res['content'] or '').strip())
    ans=m.group(1) if m else 'INVALID'
    target={None:'UNKNOWN',True:'YES',False:'NO'}[x['answers']['engine']]
    with lock:
        with path.open('a') as f:print(json.dumps(dict(seed=seed,reference=target,pred=ans,ok=int(ans==target),input=res['prompt_tokens'],output=res['completion_tokens'],finish=res['finish_reason'],rev=rev)),file=f)
if __name__=='__main__':
    path=D/'operation.jsonl'
    rev=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    done={x['seed'] for x in map(json.loads,path.open())} if path.exists() else set()
    with ThreadPoolExecutor(2) as pool:list(pool.map(probe,sorted(set(range(16200,16240))-done)))
