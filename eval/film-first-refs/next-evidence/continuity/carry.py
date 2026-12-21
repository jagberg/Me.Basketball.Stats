"""Direct wrist observations. Gaps do not count as positive evidence."""
from pathlib import Path
from math import dist
from statistics import median
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from pose_lineage import build,bodies

def supported(series,aligned):
    for j,(a,_,_) in enumerate(series):
        pts=[]
        for t,wrist,offset in series[j:]:
            if t-a>9 or (pts and t-pts[-1][0]>2):break
            pts.append((t,wrist,offset))
            if len(pts)<4 or t-a<5:continue
            if aligned:
                group=max(([p for f,k,p in pts if k==side] for side in (5,6)),key=len)
                if len(group)<3 or max(dist(x,y) for x in group for y in group)>.10:continue
            return a,t,len(pts)

def contacts(tr,ball):
    h=median(v[3] for v in tr.values())
    out=[]
    for f,(_,_,_,_,p) in tr.items():
        if f not in ball:continue
        bx,by=ball[f]
        offsets=[((p[i][0]-bx)/h,(p[i][1]-by)/h,i) for i in (5,6) if p[i][2]>=.3]
        if not offsets:continue
        x,y,k=min(offsets,key=lambda z:z[0]**2+z[1]**2)
        if x*x+y*y<=.15**2:out.append((f,k,(x,y)))
    return out

def select(seq,contacts_by_id,aligned):
    events=[]
    for k,points in enumerate(contacts_by_id):
        s=supported(points,aligned)
        if s:events.append((*s,k))
    if not events:return None
    events.sort()
    a,b,n,k=events[0]
    if len(events)>1 and events[1][0]<=b:return None
    return dict(frame=a,last=b,observed=n,body={f:[*v[0],v[3],True]for f,v in seq[k].items()if a<=f<=b})

def proposals(q,raw):
    w=q['window']
    c=round(25*w['contact'])
    seq=build([(w['start']+j,bodies(row))for j,row in enumerate(raw) if w['start']+j>=c-4])
    out={}
    for path,dx,dt,key in [('short',0,0,'short'),('long',0,0,'long'),('long',60,0,'shift'),('long',0,8,'late')]:
        ball={w['start']+j+dt:(hits[0][1]+dx,hits[0][2]) for j,hits in enumerate(q['query'][path]) if hits and w['start']+j>=c}
        tests=[contacts(tr,ball) for tr in seq]
        for aligned,suffix in [(False,'close'),(True,'carry')]:
            out[key+'_'+suffix]=select(seq,tests,aligned)
    return out

def run(mode):
    import replay as r
    rows=[]
    for g,i,q,role,points in r.stream():
        b=r.solve(q,role,{})
        rec=dict(g=g,window=q['window'],base=b,sparse=b or r.solve(q,role,points))
        rec.update(proposals(q,r.observations(mode,g,i,q)))
        rows.append(rec)
    assert len(rows)==227
    (P/('carry-'+mode+'.json')).write_text(json.dumps(rows))

if __name__=='__main__':
    a=[(t,5,(0,0))for t in (1,2,4,6)]
    assert supported(a,True)==(1,6,4)
    assert not supported(a[:-1],True)
    assert not supported(a[:-1]+[(6,5,(.11,0))],True)
    assert not select([{},{}],[a,a],True)
    for key in sys.argv[1:]:run(key)
