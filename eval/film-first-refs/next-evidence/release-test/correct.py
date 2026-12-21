"""Test the previous decision after undoing measured background motion."""
from pathlib import Path
import json,sys,numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from continue_path import travel,baseline,a,data

def correct(t,b,obs):
    M=np.eye(3)
    path={}
    for u in range(t,t+21):
        if u>t:
            A=obs[str(u)]
            if A is None:return None
            M=np.array(A)@M
        if u in b:path[u]=tuple(np.linalg.solve(M,[*b[u],1])[:2])
    return path
rows=[]
for (g,i,q,r),obs in zip(data(),a.read(P/'camera.json'),strict=True):
    assert (g,i)==(obs['g'],obs['i'])
    p=r['prior']
    b=baseline(q)
    path=correct(p['frame'],b,obs['motion']) if p else {}
    base=travel(p,b)
    new=travel(p,path or {})
    r['original']=None if base else p
    r['camera']=None if new else p
    r['both']=None if base & new else p
    if p and (base!=new or path is None):print(g,i,bool(path),base,new)
    rows.append(r)
(P/'correct.json').write_text(json.dumps(rows,separators=(',',':')))
