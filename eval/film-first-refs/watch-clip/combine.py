"""Exp-247. Model answers, with the app's own half-time break left out and the cut-off learned on the other game.
usage: combine.py K_TRAIN K_TEST"""
import json,sys
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent/'shot-evidence'))
import finder as F
from ruzzty_fusion import changeover
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
cred=F.runs.runs()


def rows(g,k,box=False):
    """Time, model margin and box measurements for each moment outside the break."""
    p=F.RUNS[g,k];d=np.load(p/'proxy.lift.npz');dur=json.loads((p/'proxy.analysis.json').read_text())['duration']
    b=changeover(d['people'],float(d['line']),dur)
    R=[json.loads(l)for l in(H/f'k{k}-{g}.jsonl').read_text().splitlines()];C=F.candidates(F.load(p));out=[]
    for r in sorted(R,key=lambda r:r['id']):
        assert abs(C[r['id']][0]-r['t'])<1e-6
        if b is None or not b[0]<=r['t']<=b[1]:out.append((r['t']-k/25,r['A']-np.logaddexp(r['B'],r['C']),C[r['id']][1]))
    return np.array([o[0]for o in out]),np.array([o[1]for o in out]),np.array([o[2]for o in out],float)


def joined(g,k,t,s,cut):
    old=[q['t']for q in cred[g,k]if q['kind']in('fga','ft')];new=F.choose(t,s,cut)
    return F.grade(F.truth(g),old+[u for u in new if all(abs(u-v)>F.TOL for v in old)])


def best(g,k,t,s):
    """Cut-off with the highest F1 for the joined list on the training game, ties to the higher cut-off."""
    n=len(F.truth(g));return max((2*a/(n+a+x),c)for c in np.unique(s)for a,x,_ in[joined(g,k,t,s,c)])[1]


if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]);tot={}
    for test,train in('QS','SQ'):
        t0,s0,X0=rows(train,a);t1,s1,X1=rows(test,b)
        lab=lambda g,t:(abs(t[:,None]-np.array(F.truth(g))[None]).min(1)<=1).astype(int)
        y0,y1=lab(train,t0),lab(test,t1);p,n=s1[y1==1],s1[y1==0]
        print(test,b,len(t1),'moments, ranking',round(float((p[:,None]>n[None]).mean()),3),'true ranks',sorted(1+int((s1>v).sum())for v in p))
        m=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,C=.1)).fit(np.column_stack((s0,X0)),y0)
        for name,u0,u1 in(('model',s0,s1),('model+boxes',m.decision_function(np.column_stack((s0,X0))),m.decision_function(np.column_stack((s1,X1))))):
            c=best(train,a,t0,u0);n_,x,miss=joined(test,b,t1,u1,c);q=tot.setdefault(name,[0,0,0]);q[0]+=n_;q[1]+=len(F.truth(test));q[2]+=x
            print(f'  {name:12} cut {c:.2f} joined {n_}/{len(F.truth(test))} extra {x} missing {miss}')
    print({k:f'{v[0]}/{v[1]} extra {v[2]}'for k,v in tot.items()})
