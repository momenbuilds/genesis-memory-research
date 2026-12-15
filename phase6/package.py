"""Export tracked research files, manifest and branch history, without Git objects."""
import json,re,subprocess,zipfile,hashlib
from pathlib import Path
def git(*args):return subprocess.check_output(['git',*args])
assert not git('status','--porcelain')
assert git('branch','--show-current').strip()==b'codex-phase6'
files=git('ls-files','-z').decode().strip('\0').split('\0')
blocked=re.compile(rb'(sk-[A-Za-z0-9_-]{20,}|[Bb]earer +[A-Za-z0-9_-]{20,}|PRIVATE[ ]KEY-----|EXPLABS_API_KEY[=][^ ]+)')
path=Path('../genesis_phase6_review.zip')
digests={}
with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for f in files:
        p=Path(f)
        assert not p.is_symlink() and not set(p.parts)&{'.env','.git','.venv','__pycache__','llm-cache'}
        assert p.suffix not in ['.gguf','.pyc','.zip','.key']
        b=git('show','HEAD:'+f)
        assert not blocked.search(b),f
        digests[f]=hashlib.sha256(b).hexdigest()
        z.writestr('genesis/'+f,b)
    z.writestr('genesis/PHASE6_COMMITS.txt',git('log','--format=%H %s','439579f..HEAD'))
    z.writestr('genesis/SHA256.json',json.dumps(digests,indent=2))
with zipfile.ZipFile(path) as z:
    assert z.testzip() is None
    assert all(hashlib.sha256(z.read('genesis/'+f)).hexdigest()==h for f,h in digests.items())
print(len(files),path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest())
