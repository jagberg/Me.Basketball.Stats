"""Test whether a cross-fitted appearance check can safely extend dual reads."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from link_trials import tree
from body import signal,seed,route,np,run,base
sys.path.insert(0,str(P))
from adapt import splits

def extend(k,p,strict,clustered):
    with np.load(P/f'scene-{k}.npz') as d:b,z=d['b'],d['z']
    with np.load(P/f'features-{k}.npz') as d:rows=d['fields']
    with np.load(base(k)) as d:crops=d['crops']
    return extend_set(p,strict,clustered,b,z,rows,crops)

def extend_set(p,strict,clustered,b,z,rows,crops):
    strong=p*strict
    direct=seed(b,rows,strong)
    if clustered:
        group,_=route.presence(b[direct,0],int(b[:,0].max()))
        direct=direct[np.isin(b[direct,0],group)]
    if len(direct)<30:return strong
    candidates=seed(b,rows,p)
    candidates=candidates[~np.isin(b[candidates,0],b[direct,0])]
    times=b[:,0].astype(int)
    assert np.allclose(times,b[:,0])
    accept=[]
    for tr,te in splits(times):
        seeds=direct[np.isin(direct,tr)]
        ids=candidates[np.isin(candidates,te)]
        if not len(ids):continue
        model=route.train(b,crops,seeds)
        if model is None:continue
        scores=model.predict_proba(z[te,6:])[:,1]
        for j in ids:
            same=te[times[te]==times[j]]
            mine=scores[np.searchsorted(te,j)]
            rival=scores[np.searchsorted(te,same[same!=j])].max(initial=0.)
            if mine>=.50 and mine-rival>=.12:accept.append(int(times[j]))
    result=np.where(np.isin(rows[:,0],np.array(accept)*25),p,strong)
    assert not np.any(result>p)
    return result

if __name__=='__main__':
    assert __debug__
    prefix=sys.argv[1]
    for k in sys.argv[2:]:
        for i in {'rs':[1],'rq':[0]}.get(k,[0,1]):
            p=signal(prefix,i,k)
            strict=tree(i,k)
            for clustered in (False,True):
                q=extend(k,p,strict,clustered)
                run(k,f'{prefix}{i}expand{int(clustered)}',q)
