import hashlib
import zipfile
from collections import defaultdict
from pathlib import Path

SHA = '50d2a982c66986937beb9ffb3aa76efe955bf3d5c6b761f4e3a7cd717c6a3229'


def movies(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != SHA:
        raise ValueError('MovieLens archive checksum differs')
    events, items = defaultdict(dict), {}
    with zipfile.ZipFile(path) as z:
        for line in z.read('ml-100k/u.item').splitlines():
            f = line.split(b'|')
            votes = (1,) + tuple(int(f[5+i]) for i in (1,5,8,14))
            items[int(f[0])] = votes + tuple(1-x for x in votes)
        for line in z.read('ml-100k/u.data').splitlines():
            u,i,r,t = map(int,line.split())
            events[u][t] = min(events[u].get(t,(10000,0)),(i,int(r>=4)))
    for records in events.values():
        if len(records)>1:
            yield [(items[i],y,y) for t,(i,y) in sorted(records.items())]
