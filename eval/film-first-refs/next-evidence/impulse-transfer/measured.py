"""Frame-local measurements and guarded gap completion. No labels or identity."""
from pathlib import Path
from math import dist
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from challenge import a,baseline,replay

def direct(g,i,source,start,end):
    name,mode={'wide':('rfplus','wide'),'tight':('rfplus','tight'),'deim':('deim','wide')}[source]
    data=a.zipped(P/'measurements'/name/mode/g/f'{i:03}.json.gz')
    m=data['meta']
    assert (m['start'],m['end'],len(data['rows']))==(start,end,end-start)
    out={}
    for f,pts in enumerate(data['rows'],start):
        hit=max(((s,x,y)for s,x,y,k in pts if k==1 and s>=.30),default=None)
        if hit:out[f]=hit[1:]
    return out

def supported(path,observed):
    return {t:p for t,p in path.items()if t in observed and dist(p,observed[t])<=12}

def fill(path,observed):
    full=path.copy()
    for t,pt in observed.items():
        if t in path:continue
        prev=next((u for u in range(t-1,t-4,-1)if u in path),None)
        post=next((u for u in range(t+1,t+4)if u in path),None)
        if prev is None or post is None:continue
        target=[x+(y-x)*(t-prev)/(post-prev) for x,y in zip(path[prev],path[post])]
        if dist(target,pt)<=12:full[t]=pt
    return full

def variants(g,i,q,names):
    w=q['window']
    path=baseline(q)
    yield 'real',path
    observed={}
    for name in names:
        pts=direct(g,i,name,w['start'],w['stop'])
        observed[name]={f:p for f,p in pts.items() if f>=round(w['contact']*25)}
    if 'deim' in names:
        observed['two']=supported(observed['wide'],observed['deim'])
    for name,pts in observed.items():
        yield name,pts
        yield name+'_agree',supported(path,pts)
        yield name+'_fill',fill(path,pts)

if __name__=='__main__':
    x={0:(0,0),2:(20,0)}
    assert fill(x,{1:(10,0),3:(30,0)})=={**x,1:(10,0)}
    assert fill(x,{1:(10,13)})==x and supported(x,{0:(13,0)})=={}
    replay(lambda g,i,q:variants(g,i,q,sys.argv[2:]),sys.argv[1]+'.json')
