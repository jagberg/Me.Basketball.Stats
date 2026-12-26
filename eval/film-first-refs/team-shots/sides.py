"""Which end does Ruzzty attack before half-time? Defenders stand nearer the basket, so ours is the end where the Ruzzty kit is farther away."""
import json,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE),str(HERE.parents[2])];import count

def cue(run):
    """Above zero: Ruzzty attacks the left end first. Two kit rules, each as a score in standard errors."""
    import ruzzty_identity as ri
    with np.load(run/'proxy.npz') as z:people,crops,o,n=z['people'],z['crops'],z['objects'],int(z['seconds'])
    F=np.vstack([ri.measure(crops[j:j+500]) for j in range(0,len(crops),500)]);line=json.loads((run/'proxy.identity.json').read_text())['far_sideline_y'] or 0
    s,e=count.halftime(people,n);idx=[[] for _ in range(n)];out=[]
    for j,t in enumerate(people[:,0].astype(int)):
        if t<n and people[j,3]+people[j,5]/2>line+3:idx[t].append(j)
    for K in (F[:,0]>.45,(F[:,0]>.3)&(F[:,1]>.12)):
        D={True:[],False:[]}
        for t,_,_,x,*_ in o[(o[:,1]==10)&(o[:,2]>.38)]:
            t=int(t)
            if s<t<e or t>=n or len(idx[t])<7:continue
            J=np.array(idx[t]);r=np.argsort(np.argsort(abs(people[J,2]-x)))/(len(J)-1);q=K[J]
            if 2<=q.sum()<=len(J)-2:D[bool((x<480)==(t<(s+e)/2))].append(r[q].mean()-r[~q].mean())
        a,b=np.array(D[True]),np.array(D[False]);out.append(round(float((a.mean()-b.mean())/np.sqrt(a.var()/len(a)*10+b.var()/len(b)*10)),2))
    return out,(s,e)

if __name__=='__main__':
    import ends
    for g,f in ends.TUNE.items():print(g,cue(ends.ROOT/f))
