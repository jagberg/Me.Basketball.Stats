"""Fixed-candidate tests. Perturb only ball inputs, not prior body tracking."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from arc import a,arc,data,travel,perturb
from escape import shifted,baseline
import numpy as np

def veto(p,b):return bool(travel(p,b)or arc(p,b))
def run():
    rows=[]
    for (g,i,q,r),obs in zip(data(),a.read(P/'camera.json'),strict=True):
        b=baseline(q)
        p=r['prior']
        for dt in range(-24,25):
            r['dt'+str(dt)]=None if veto(p,shifted(b,dt))else p
        for j in range(20):
            b2={f:z for f,z in b.items() if not p or f-p['frame']not in (j,j+1)}
            r[f'gap{j}']=None if veto(p,b2)else p
        if p:
            M=np.eye(3)
            cleaned={}
            for u in range(p['frame'],p['frame']+21):
                if u>p['frame']:
                    A=obs['motion'][str(u)]
                    if A is None:
                        cleaned={}
                        break
                    M=np.array(A)@M
                if u in b:cleaned[u]=tuple(np.linalg.solve(M,[*b[u],1])[:2])
            r['camera']=None if veto(p,cleaned)else p
        else:r['camera']=None
        rows.append(r)
    assert len(rows)==227 and all(r['camera']==r['dt0']for r in rows)
    (P/'stress.json').write_text(json.dumps(rows,separators=(',',':')))
if __name__=='__main__':run()
