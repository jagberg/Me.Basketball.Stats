"""Source-only, time-blocked tuning of the procedural reader. No review files."""
import sys,time,json,itertools,os
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from experiment import data,weak,pool,np,torch,lru_cache
from ink import augment
sys.path.insert(0,str(P.parents[1]/'digit-pairs'))
from recognize import restore
from torch.nn import functional as F

@lru_cache(maxsize=1)
def render():
    with np.load(P/'procedural.npz') as z:x,y=z['x'],z['y']
    v=y[:,0]*10+y[:,1]
    return x,y,np.flatnonzero(v==42),np.flatnonzero(v==15)

@lru_cache(maxsize=2)
def corpus(i):
    selected,y=weak(i)
    key='sq'[i]
    a,b=data(key),data(key+'l')
    assert np.array_equal(a['fields'],b['fields'])
    return {k:np.stack([d[k][selected] for d in (a,b)]) for k in ('x','kit','good')},y[selected],a['fields'][selected,0].astype(int)//25

def splits(times):
    for fold in range(3):
        test=(times//60)%3==fold
        train=~test&(times%60>1)&(times%60<58)
        assert not np.isin(times[train],(times[test,None]+np.arange(-2,3)).ravel()).any()
        yield np.flatnonzero(train),np.flatnonzero(test)

def prob(z):
    return F.softmax(z[:,:11],1)[:,4]*F.softmax(z[:,11:],1)[:,2]

def fit(i,idx,cfg,seed,extra=None):
    frozen,temporal,noise,hard,rehearse,rate,epochs=cfg
    rng=np.random.default_rng(seed)
    torch.manual_seed(seed)
    net=restore()
    for layer in net[:frozen]:layer.requires_grad_(False)
    opt=torch.optim.AdamW((p for p in net.parameters() if p.requires_grad),lr=rate,weight_decay=.003)
    samples,y,_=corpus(i)
    pos=idx[y[idx]]
    neg=idx[~y[idx]]
    assert len(pos)>0 and len(neg)>0
    sx,sy,sp,sn=render()
    for epoch in range(epochs):
        net.train()
        for layer in net[:frozen]:layer.eval()
        if epoch==int(epochs*.7):opt.param_groups[0]['lr']*=.25
        for _ in range(max(1,len(idx)//64)):
            ids=np.r_[rng.choice(pos,32),rng.choice(neg,32)]
            res=rng.integers(0,2,len(ids))
            frame=rng.integers(0,5,len(ids)) if temporal else np.zeros(len(ids),int)
            ok=samples['good'][res,ids,frame]&samples['kit'][res,ids,frame]
            frame[~ok]=0
            x=samples['x'][res,ids,frame]
            if epoch%3:x=augment(x,rng)
            if noise:
                x+=rng.normal(0,rng.uniform(.005,.085),x.shape).astype('f')
            if extra is not None:
                x[32:32+extra.size]=extra.sample(rng)
            j=np.r_[rng.choice(sp,8),rng.choice(sn,8),rng.integers(len(sx),size=16)]
            batch=np.concatenate([x,sx[j]]) if rehearse else x
            z=net(torch.from_numpy(batch[:,None]))
            q=prob(z[:64]).clamp(1e-6,1-1e-6)
            target=torch.from_numpy(y[ids].astype('f'))
            err=F.binary_cross_entropy(q,target,reduction='none')
            if hard:err=err*(1+hard*q.detach()*(1-target))
            loss=err.mean()
            if rehearse:
                t=torch.from_numpy(sy[j])
                loss=loss+rehearse*(F.cross_entropy(z[64:,:11],t[:,0])+F.cross_entropy(z[64:,11:],t[:,1]))
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
    net.eval()
    return net

def predict(net,d):
    mask=d['kit']&d['good']
    p=np.zeros(mask.shape,'f')
    if mask.any():
        with torch.inference_mode():
            p[mask]=torch.cat([prob(net(x)) for x in torch.split(torch.from_numpy(d['x'][mask][:,None]),512)]).numpy()
    return pool(p,d)

def trial(i,cfg,seed):
    d,y,t=corpus(i)
    scores=np.full((2,len(y),2),np.nan)
    for fold,(train,test) in enumerate(splits(t)):
        net=fit(i,train,cfg,seed+fold)
        for res in (0,1):
            scores[res,test]=predict(net,{k:v[res,test] for k,v in d.items()})
    assert np.isfinite(scores).all()
    out=[]
    for j,cut in itertools.product((0,1),(.8,.95)):
        calls=scores[:,:,j]>=cut
        tp=calls[:,y].sum(1)
        fp=calls[:,~y].sum(1)
        obj=tp/y.sum()-4*fp/(~y).sum()
        out.append(dict(score=float((obj.mean()+obj.min())/2),pool=j,cut=cut,tp=tp.tolist(),fp=fp.tolist()))
    return out

def configs():
    grid=list(itertools.product((0,6,10,12),(True,False),(False,True),(0,3),(.25,1.,0.),(.00015,.0006),(6,12)))
    np.random.default_rng(6231).shuffle(grid)
    return grid

if __name__=='__main__':
    assert __debug__
    start=time.monotonic()
    limit=int(sys.argv[1])
    count=int(sys.argv[2])
    seed=int(sys.argv[3])
    log=P/f'cv-{seed}.jsonl'
    done=set()
    if log.exists():
        for line in log.read_text().splitlines():
            r=json.loads(line)
            assert r['cfg']==list(configs()[r['id']])
            done.add((r['id'],r['source']))
    for j,cfg in enumerate(configs()[:count]):
        for i in (0,1):
            if (j,i) in done:continue
            if time.time()>=limit:sys.exit()
            now=time.monotonic()
            result=trial(i,cfg,seed)
            row=dict(id=j,source=i,cfg=cfg,seconds=round(time.monotonic()-now,2),result=result)
            with log.open('a') as out:print(json.dumps(row),file=out)
            print(j,i,round(time.monotonic()-start,2),row['seconds'],max(result,key=lambda x:x['score']),flush=True)
