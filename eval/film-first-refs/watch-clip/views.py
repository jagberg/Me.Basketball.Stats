"""Compare first-pass wide answers, closer-view answers and their average at k = 1 on Ruzzty."""
import json,sys
from pathlib import Path
import numpy as np,combine as c
F=c.F;m=lambda r:r['A']-np.logaddexp(r['B'],r['C'])
def rank(u,y):p,n=u[y],u[~y];return round(float((p[:,None]>n[None]).mean()+.5*(p[:,None]==n[None]).mean()),3)
def data(g,k=1):
    t,s,X=c.rows(g,k);f=Path(f'k{k}-{g}-close.jsonl');A={round(r['t']-k/25,3):m(r)for r in map(json.loads,f.read_text().splitlines())}
    n=np.array([A.get(round(float(u),3),np.nan)for u in t]);T=np.array(F.truth(g));y=abs(t[:,None]-T[None]).min(1)<=1
    return dict(t=t,y=y,wide=s,close=np.where(np.isnan(n),s-6,n),mean=np.where(np.isnan(n),s-6,(s+n)/2))
if __name__=='__main__':
    G=sys.argv[1];D={g:data(g)for g in G}
    for v in('wide','close','mean'):
        for g in G:
            d=D[g];u=d[v];oc=max((c.joined(g,1,d['t'],u,q)[:2]for q in np.unique(u)),key=lambda r:2*r[0]/(len(F.truth(g))+sum(r)))
            o='GQS'.replace(g,'').replace('G','');cut=c.best(o,1,D[o]['t'],D[o][v])if o in D else None
            print(f"{v:6}{g} rank {rank(u,d['y'])} true ranks {sorted(int((u>x).sum())+1 for x in u[d['y']])} best cut {oc}",'' if cut is None else f"learned cut {cut:.2f} -> {c.joined(g,1,d['t'],u,cut)}")
