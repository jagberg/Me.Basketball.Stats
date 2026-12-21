"""Evaluate proposal retention. No review labels in coordinate matching."""
from pathlib import Path
from scipy.optimize import linear_sum_assignment
import numpy as np
import sys
P=Path(__file__).resolve().parent

def align(native,low):
    assert all(np.all(np.diff(a[:,0])>=0) and np.all(a[:,1]==3) for a in (native,low))
    out=np.full(len(native),-1,int)
    for t,i,n in zip(*np.unique(native[:,0],return_index=True,return_counts=True)):
        a,b=np.searchsorted(low[:,0],[t,t+1])
        if a==b:continue
        h=native[i:i+n,6,None]
        ratio=low[None,a:b,6]/h
        dist=np.linalg.norm(native[i:i+n,None,3:5]-low[None,a:b,3:5],axis=-1)
        allowed=(ratio>=.5)&(ratio<=2)&(dist<=np.maximum(6,.5*h))
        r,c=linear_sum_assignment(np.where(allowed,dist,1e7))
        ok=allowed[r,c]
        out[i+r[ok]]=a+c[ok]
    assert len(np.unique(out[out>=0]))==(out>=0).sum()
    return out

def paired(g):
    k='sq'[g]
    with np.load(P/f'{k}l.npz') as native,np.load(P/f'r{k}.npz') as reduced:
        return align(native['fields'],reduced['fields'])

if __name__=='__main__':
    sys.path.insert(0,str(P))
    from score import patches
    example=np.array([[0,3,1,4,7,10,10],[0,3,1,8,7,10,10],[1,3,1,8,7,10,10]],float)
    assert align(example,example[1:2]).tolist()==[-1,0,-1]
    assert align(example,example).tolist()==[0,1,2]
    for g in (0,1):
        link=paired(g)
        j,y=patches(g)
        for label,sel in [('42',y=='42'),('other',(y!='42')&(y!='U')),('unclear',y=='U')]:
            print(g,label,(link[j[sel]]>=0).sum(),sel.sum())
