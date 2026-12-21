"""Require a later direct observation on the same person as the catch."""
from pathlib import Path
from math import dist
import json,sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from challenge import a,focused,parse,perturb

def support(seq,p,b):
    f=p['frame']
    best=0
    for tr in seq:
        errs=[dist(o[0],p['body'][u][:2])for u,o in tr.items() if u in p['body']and p['body'][u][3]]
        if len(errs)<2 or sum(errs)/len(errs)>12:continue
        pts=[u for u,_,_ in a.contacts(tr,b)if f-2<=u<=f+14]
        if not pts or pts[0]>f+3:continue
        best=max(best,1)
        if any(u>=pts[0]+5 for u in pts):best=max(best,2)
        if any(u>=pts[0]+9 for u in pts):best=max(best,3)
    return best

def run():
    rows=[]
    for (g,i,q,row),old in zip(a.inputs(),a.read(P/'stable.json'),strict=True):
        assert row['window']==old['window']
        p=row['prior']=parse(old['small'])
        if p:views=[a.observations(g,i,v,q['window']['start'])for fn in (a.views,focused)for v in fn(g,i)]
        for key,path in perturb(g,i,q):
            if key not in ('real','early','late','left','right','reflection'):continue
            votes=[support(s,p,path)for s in views]if p else [0]*6
            for n in range(1,4):
                row[key+str(n)]=p if sorted(votes)[-2]>=n else None
                if key=='real':row['split'+str(n)]=p if min(max(votes[:3]),max(votes[3:]))>=n else None
        rows.append(row)
    (P/'retention.json').write_text(json.dumps(rows,separators=(',',':')))

if __name__=='__main__':
    assert not support([],dict(frame=10),{})
    run()
