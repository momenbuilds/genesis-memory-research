from src.evaluation.analyze import load
from src.evaluation.secondary import write
from statistics import median,mean


def process():
    data=load('batch')
    assert len(data)==256
    out=[]
    for bits in (4,16):
        for noise in (.1,.3):
            for n in (1,16,128):
                for m in ('full','warm','individual','memo','majority'):
                    rows=[r for item in data if item['bits']==bits and item['noise']==noise
                          for r in item['cases'] if r['n']==n and r['method']==m]
                    assert len(rows)==64 and not any(r['errors'] for r in rows)
                    out.append(dict(bits=bits,noise=noise,q=n,method=m,
                                    reads=mean(r['distinct'] for r in rows),
                                    calls=mean(r['calls'] for r in rows),
                                    us=median(r['ns'] for r in rows)/1000,
                                    certified=sum(r['hit'] for r in rows)))
    write('batch',out)


if __name__=='__main__':
    process()
