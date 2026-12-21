"""Rank within each training film only. Never use test labels or scores here."""
from pathlib import Path
import sys,json,time
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from adapt import configs,trial,np,fit,corpus,predict,data,torch

SEEDS=(71423,8921,43628,9173,39931)
FIT_SEEDS=(88910,100543,35968)

def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

def initial():
    lines=rows(P/'cv-71423.jsonl')
    grid=configs()
    valid={j for j in range(len(grid)) if {r['source'] for r in lines if r['id']==j}=={0,1}}
    assert len(valid)>=12
    result={}
    for r in lines:
        if r['id'] in valid:
            k=(r['source'],r['id'],SEEDS[0])
            assert k not in result and r['cfg']==list(grid[r['id']])
            result[k]=r['result']
    return result

def top(base,i):
    return sorted((j for g,j,s in base if g==i and s==SEEDS[0]),
                  key=lambda j:-max(v['score'] for v in base[i,j,SEEDS[0]]))[:12]

def repeat():
    base=initial()
    grid=configs()
    path=P/'repeat.jsonl'
    for r in rows(path):
        assert list(grid[r['id']])==r['cfg']
        base[r['source'],r['id'],r['seed']]=r['result']
    for i in (0,1):
        for j in top(base,i):
            for s in SEEDS[1:]:
                if (i,j,s) in base:continue
                start=time.monotonic()
                v=trial(i,grid[j],s)
                base[i,j,s]=v
                with path.open('a') as out:print(json.dumps(dict(id=j,source=i,seed=s,cfg=grid[j],result=v)),file=out)
                print(i,j,s,round(time.monotonic()-start,2),flush=True)
    for i in (0,1):
        options=[]
        for j in top(base,i):
            for idx,r in enumerate(base[i,j,SEEDS[0]]):
                scores=[base[i,j,s][idx]['score'] for s in SEEDS]
                options.append(dict(id=j,cfg=grid[j],pool=r['pool'],cut=r['cut'],score=np.mean(scores)-np.std(scores),values=scores))
        ranking=sorted(options,key=lambda o:-o['score'])
        print('selected',i,ranking[0],flush=True)
        (P/f'ranking-{i}.json').write_text(json.dumps(ranking,indent=2))

def finalists(i):
    choice=rows_single(P/f'ranking-{i}.json')[0]
    assert tuple(choice['cfg'])==configs()[choice['id']]
    nets=[]
    for seed in FIT_SEEDS:
        net=fit(i,np.arange(len(corpus(i)[1])),choice['cfg'],seed)
        nets.append(net)
    return choice,nets

def rows_single(path):
    return json.loads(path.read_text())

def apply_to(i,choice,nets,keys,prefix):
    for k in keys:
        assert k not in ('sq'[i],'sq'[i]+'l','r'+'sq'[i])
        start=time.monotonic()
        d=data(k)
        dest=P/f'{prefix}-{i}-{k}.npz'
        raw=np.stack([predict(net,d) for net in nets])
        scores=np.median(raw,axis=0)
        calls=scores[:,choice['pool']]>=choice['cut']
        assert not calls[~d['kit'][:,0]].any()
        if dest.exists():
            with np.load(dest) as old:assert np.array_equal(old['raw'],raw)
        else:
            with dest.open('xb') as f:np.savez(f,raw=raw,calls=calls)
        print(prefix,i,k,len(calls),int(calls.sum()),round(time.monotonic()-start,2),flush=True)

if __name__=='__main__':
    assert __debug__
    repeat()
    for i in (0,1):
        target='qs'[i]
        apply_to(i,*finalists(i),[target,target+'l','r'+target,'a'],'adapt')
