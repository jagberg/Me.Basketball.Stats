"""Cross-fit a person-specific rejection test on one designated absence recording."""
from pathlib import Path
import sys,json,time
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from adapt import fit,corpus,splits,np,data,predict,lru_cache,configs
from select_model import rows,apply_to,FIT_SEEDS

@lru_cache(maxsize=1)
def aces():
    d=data('a')
    eligible=d['kit'][:,0]
    scores=d['digits'][:,0,4]*d['digits'][:,0,13]
    return ({k:d[k][eligible] for k in ('x','kit','good')},
            d['fields'][eligible,0].astype(int)//25,scores[eligible])

class Negatives:
    def __init__(self,idx,size,method):
        self.size=size
        self.idx=idx
        self.method=method
        d,_,scores=aces()
        self.focus=idx[np.argsort(scores[idx])[-max(48,len(idx)//24):]]
        self.x=d['x'][:,0]

    def sample(self,rng):
        n={'uniform':0,'hard':self.size,'mix':self.size//2}[self.method]
        ids=np.r_[rng.choice(self.focus,n),rng.choice(self.idx,self.size-n)]
        return self.x[ids]

def test(i,cfg,size,method,seed):
    d,y,t=corpus(i)
    a,at,_=aces()
    scores=np.full((2,len(y),2),np.nan)
    errors=np.full((len(at),2),np.nan)
    for fold,((tr,te),(atr,ate)) in enumerate(zip(splits(t),splits(at),strict=True)):
        neg=Negatives(atr,size,method) if size else None
        net=fit(i,tr,cfg,seed+fold,extra=neg)
        for res in (0,1):
            scores[res,te]=predict(net,{k:v[res,te] for k,v in d.items()})
        errors[ate]=predict(net,{k:v[ate] for k,v in a.items()})
    assert np.isfinite(scores).all() and np.isfinite(errors).all()
    out=[]
    for j in (0,1):
        for cut in (.80,.95):
            calls=scores[:,:,j]>=cut
            tp=calls[:,y].sum(1)
            fp=calls[:,~y].sum(1)
            absent=int((errors[:,j]>=cut).sum())
            obj=tp/y.sum()-4*fp/(~y).sum()
            score=float((obj.mean()+obj.min())/2-20*absent/len(at))
            out.append(dict(score=score,pool=j,cut=cut,tp=tp.tolist(),fp=fp.tolist(),absent=absent))
    return out

def shortlist(i):
    options=json.loads((P/f'ranking-{i}.json').read_text())
    return list(dict.fromkeys(row['id'] for row in options))[:6]

def tune(seeds,limit):
    path=P/'reject.jsonl'
    done={(r['i'],r['id'],r['size'],r['method'],r['seed']) for r in rows(path)}
    grid=configs()
    for seed in seeds:
        for pair in zip(shortlist(0),shortlist(1),strict=True):
            for size,method in [(0,'uniform')]+[(n,m) for n in (8,16,24) for m in ('uniform','hard','mix')]:
                for i,j in enumerate(pair):
                    if (i,j,size,method,seed) in done:continue
                    if time.time()>=limit:return
                    start=time.monotonic()
                    v=test(i,grid[j],size,method,seed)
                    record=dict(i=i,id=j,cfg=grid[j],size=size,method=method,seed=seed,result=v)
                    with path.open('a') as out:print(json.dumps(record),file=out)
                    print(i,j,size,method,seed,round(time.monotonic()-start,2),max(v,key=lambda x:x['score']),flush=True)

def rank(i):
    grouped={}
    for row in rows(P/'reject.jsonl'):
        if row['i']!=i:continue
        assert tuple(row['cfg'])==configs()[row['id']]
        for obs in row['result']:
            k=(row['id'],row['size'],row['method'],obs['pool'],obs['cut'])
            grouped.setdefault(k,{})[row['seed']]=obs['score']
    seeds=max(len(v) for v in grouped.values())
    result=[]
    for (j,n,m,pool,cut),v in grouped.items():
        if len(v)!=seeds:continue
        scores=list(v.values())
        result.append(dict(id=j,cfg=configs()[j],size=n,method=m,pool=pool,cut=cut,
                           score=np.mean(scores)-np.std(scores),values=scores))
    return sorted(result,key=lambda x:-x['score'])

def finalists(i):
    choice=rank(i)[0]
    ids=np.arange(len(corpus(i)[1]))
    extra=Negatives(np.arange(len(aces()[1])),choice['size'],choice['method']) if choice['size'] else None
    nets=[fit(i,ids,choice['cfg'],seed,extra) for seed in FIT_SEEDS]
    return choice,nets

if __name__=='__main__':
    assert __debug__
    tune([38291,68492,28495],int(sys.argv[1]))
    for i in (0,1):
        options=rank(i)
        (P/f'reject-rank-{i}.json').write_text(json.dumps(options,indent=2))
        print('best',i,options[0],flush=True)
        t='qs'[i]
        apply_to(i,*finalists(i),[t,t+'l','r'+t,'a'],'reject')
