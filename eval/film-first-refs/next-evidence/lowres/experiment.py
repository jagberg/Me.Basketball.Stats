"""Train using only machine-linked weak examples from a different recording."""
from pathlib import Path
import sys,time
P=Path(__file__).resolve().parent
sys.path[:0]=[str(P.parent/'number-transfer'),str(P.parents[1]/'read-42')]
from ink import np,fit,predict,torch
from train import WEAK,checked,STORE,models
from functools import lru_cache

@lru_cache(maxsize=4)
def data(key):
    path=P/f'features-{key}.npz'
    with np.load(path) as z:
        return {k:z[k] for k in ('fields','kit','good','digits','x')}

def weak(source):
    assert source in (0,1)
    with np.load(checked(STORE/f'weak-{source}.npz',WEAK[source])) as z:
        pos,neg=z['pos'],z['neg']
    assert not (pos&neg).any()
    return pos|neg,pos

def pool(scores,d):
    valid=d['kit']&d['good']
    assert valid.shape==scores.shape and np.all((scores>=0)&(scores<=1))
    eligible=valid[:,0]
    mid=np.where(eligible,scores[:,0],0.)
    result=np.zeros_like(mid)
    yes=eligible&(valid.sum(1)>=3)
    result[yes]=np.nanmedian(np.where(valid[yes],scores[yes],np.nan),axis=1)
    return np.stack([mid,result],1)

def learn(source,mode):
    keys={'native':[''],'low':['l'],'mixed':['','l']}[mode]
    features=[data('sq'[source]+k) for k in keys]
    ix,y=weak(source)
    with np.load(STORE/f'{source}.npz') as z:
        assert all(np.array_equal(a['fields'],z['fields']) for a in features)
    def get(name):return np.concatenate([a[name][ix,0] for a in features])
    labels=np.tile(y[ix],len(keys))
    tree=dict(models())['trees'].fit(get('digits'),labels)
    cnn=fit(get('x'),labels)[1]
    return tree,cnn

def apply(model,d):
    tree,cnn=model
    allowed=d['kit']&d['good']
    scores=np.zeros(allowed.shape,'f')
    scores[allowed]=tree.predict_proba(d['digits'][allowed])[:,1]
    a=pool(scores,d)
    with torch.inference_mode():
        scores[allowed]=torch.cat([cnn(x).sigmoid()[:,0] for x in torch.split(torch.from_numpy(d['x'][allowed][:,None]),512)]).numpy().round(6)
    return a,pool(scores,d)

def run(source,mode,targets):
    assert all(t[0] != 'sq'[source] for t in targets)
    start=time.monotonic()
    model=learn(source,mode)
    print('trained',source,mode,time.monotonic()-start,flush=True)
    for t in targets:
        tree,cnn=apply(model,data(t))
        dest=P/f'pred-{source}-{mode}-{t}.npz'
        if dest.exists():
            with np.load(dest) as old:
                assert np.array_equal(tree,old['tree']) and np.array_equal(cnn,old['cnn'])
        else:
            with dest.open('xb') as f:np.savez(f,tree=tree,cnn=cnn)
        print(t,len(tree),time.monotonic()-start,flush=True)
if __name__=='__main__':
    assert __debug__
    for mode in ('native','low','mixed'):
        for source in (0,1):
            target='qs'[source]
            run(source,mode,sys.argv[1:] or [target,target+'l'])
