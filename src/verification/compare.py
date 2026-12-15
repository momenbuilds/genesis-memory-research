"""Compare deterministic core outcomes, excluding environment, clock and commit."""
import json,hashlib,sys
from pathlib import Path


def strip(obj):
    if isinstance(obj,list):
        return [strip(x) for x in obj]
    if isinstance(obj,dict):
        return {k:strip(v) for k,v in obj.items() if k not in
                ('commit','python','hardware','seconds','ns') and not k.endswith('_ns')}
    return obj


def digest(path):
    raw=[strip(json.loads(r)) for r in path.read_text().splitlines()]
    encoded=json.dumps(raw,sort_keys=True,separators=(',',':')).encode()
    return len(raw),hashlib.sha256(encoded).hexdigest()


def compare(target,studies):
    for study in studies:
        path=Path('results/raw')/(study+'.jsonl')
        a,b=digest(path),digest(target/path)
        assert a==b,(study,a,b)
        print(study,*a)


if __name__=='__main__':
    compare(Path(sys.argv[1]),sys.argv[2:] or 'screen confirm cost copies bounds edits batch transfer recurrence'.split())
