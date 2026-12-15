"""Run in an isolated copy. Leave the released evidence in place."""
from pathlib import Path
import argparse,subprocess,sys,tempfile,shutil,json,urllib.request,hashlib,os
from benchmarks.datasets.movies import SHA

ROOT=Path(__file__).resolve().parent
EXPERIMENTS=('screen','confirm','cost','bounds','edits','batch','transfer','recurrence','reader')


def stage(target):
    for name in ('src','experiments','benchmarks/generators','benchmarks/datasets',
                 'benchmarks/splits','tests','mathematics'):
        shutil.copytree(ROOT/name,target/name,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    for p in ('raw','statistics','processed','figures'):
        (target/'results'/p).mkdir(parents=True)
    # A self-contained local revision for the original scripts, including in ZIP builds.
    def git(*args):
        subprocess.run(['git','-c','user.name=Genesis reproduction','-c','user.email=local@localhost',
                        '-c','core.hooksPath=/dev/null','-c','commit.gpgsign=false',*args],
                       cwd=target,check=True)
    git('init','-q')
    git('add','.')
    git('commit','-qm','Isolated reproduction snapshot')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('job',choices=EXPERIMENTS+('core','audit'))
    p.add_argument('--movies',type=Path)
    p.add_argument('--out',type=Path)
    args=p.parse_args()
    if args.out:
        t=args.out.resolve()
        if t.is_relative_to(ROOT):
            p.error('Use a new directory outside this release')
        t.mkdir(parents=True)
    else:
        t=Path(tempfile.mkdtemp(prefix='genesis-repro-'))
    print('Fresh run directory',t,flush=True)
    stage(t)
    def run(*cmd):
        subprocess.run([sys.executable,'-B',*cmd],cwd=t,check=True)
    run('-m','unittest','discover','-s','tests')
    if args.job=='audit':
        for f in (ROOT/'results/raw').glob('*.jsonl'):
            shutil.copy(f,t/'results/raw'/f.name)
        for script in ('public/check','public/locomo/check','distractors/check'):
            subprocess.run([sys.executable,'-IB','benchmarks/'+script+'.py'],cwd=ROOT,check=True)
    else:
        for name in (EXPERIMENTS[:-1] if args.job=='core' else (args.job,)):
            extra=[]
            if name=='confirm':
                archive=args.movies.resolve() if args.movies else t/'ml.zip'
                if not args.movies:
                    urllib.request.urlretrieve('https://files.grouplens.org/datasets/movielens/ml-100k.zip',archive)
                if hashlib.sha256(archive.read_bytes()).hexdigest()!=SHA:
                    raise ValueError('Unexpected data revision')
                extra=[str(archive)]
            run('-m','experiments.scripts.'+name,*extra)
    if args.job in ('core','confirm','audit'):
        run('-m','src.evaluation.analyze','confirm')
    if args.job in ('core','audit'):
        for m in ('secondary','corrections','batches','transfer','recurrence'):
            run('-m','src.evaluation.'+m)
    if args.job in ('reader','audit') and (t/'results/raw/reader.jsonl').exists():
        run('-m','src.evaluation.analyze','reader')
    if args.job=='audit':
        for path in sorted((t/'results').glob('*/*')):
            if path.suffix in ('.json','.csv'):
                assert path.read_bytes()==(ROOT/path.relative_to(t)).read_bytes(),path
        print('Recomputed summary bytes match.')


if __name__=='__main__':
    main()
