import json, random, time, subprocess, urllib.request, platform
from benchmarks.generators.stream import stream
from src.memory.filter import emit
from src.context.certificate import decide

BASE='http://127.0.0.1:19473/api/'
MODEL='genesis-qwen'
OPTIONS=dict(temperature=0, seed=42, num_ctx=2048, num_predict=1, num_thread=4, num_gpu=0)


def api(path, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    with urllib.request.urlopen(urllib.request.Request(BASE+path, data=data,
                                headers={'Content-Type':'application/json'}),timeout=100) as r:
        return json.load(r)


def bits(x):
    return ''.join(map(str,x[:4]))


def prompt(rows, idx):
    task = ('Predict one digit, 0 or 1. The output copies one of four input bits or its inverse. '
            'The rule can change and a few past outputs are noisy. Examples oldest first.\n')
    examples = ''.join(f'{bits(rows[i][0])} -> {rows[i][2]}\n' for i in idx)
    return ('<|im_start|>system\nReply with a single digit.<|im_end|>\n<|im_start|>user\n'
            +task+examples+bits(rows[-1][0])+' -><|im_end|>\n<|im_start|>assistant\n')


def main():
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    tag=next(m for m in api('tags')['models'] if m['name']==MODEL+':latest')
    env=dict(commit=commit, python=platform.python_version(), ollama=api('version'), digest=tag['digest'])
    start=time.monotonic()
    with open('results/raw/reader.jsonl','x') as f:
        for seed in range(9000,9064):
            if time.monotonic()-start>1200:
                break
            rows=list(stream(seed,'drift',65))
            x,y,_=rows[-1]
            log=[emit(z,o) for z,_,o in rows[:-1]]
            a,n=decide(log,x)
            rng=random.Random(seed+333)
            groups=dict(none=[],all=list(range(64)),last8=list(range(56,64)),
                        suffix=list(range(64-n,64)),sample=sorted(rng.sample(range(64),n)))
            for name in rng.sample(list(groups),len(groups)):
                text=prompt(rows,groups[name])
                r=api('generate',dict(model=MODEL,raw=True,prompt=text,stream=False,options=OPTIONS))
                value=r['response'].strip()
                row=dict(**env,seed=seed,condition=name,label=y,filter=a,n=n,chars=len(text),
                         raw=r['response'],correct=int(value==str(y)),valid=int(value in ('0','1')),
                         input=r.get('prompt_eval_count'),output=r.get('eval_count'),ns=r['total_duration'])
                print(json.dumps(row),file=f,flush=True)


if __name__=='__main__':
    main()
