"""Localize measurements to plausible onset regions using the short ball path alone."""
import sys,json
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from perturb import test,r

def eligible(q):
    w=q['window']
    c=round(w['contact']*25)-w['start']
    pts=[(i,p[0][2])for i,p in enumerate(q['query']['short'])if p and i>=c]
    starts=[]
    for j,(t,y) in enumerate(pts):
        if t>c+40:break
        early=next(((u,z)for u,z in pts[:j]if 2<=t-u<=5),None)
        if early is None:continue
        speed=(y-early[1])/(t-early[0])
        if speed<3:continue
        span=[]
        for u,z in pts[j:]:
            if u>t+9:break
            span.append(z)
            if u-t>=5 and len(span)>=3:
                if (z-y)/(u-t)<=.8*speed and max(span)-z<=12:starts.append((t,u))
                break
    return starts

def schedule(q,base,pad):
    first=eligible(q)
    start=q['window']['start']
    if base:
        a,b=base['frame']-start,base['last']-start
        first=[(t,u) for t,u in first if abs(a-t)<=5]+[(a,b)]
    requested=set()
    for t,u in first:
        requested.update(range(max(0,t-pad),min(91,u+pad+1)))
    return requested

def run():
    rows=[]
    counts={k:0 for k in (4,8,12,20)}
    before=json.loads((P/'pair.json').read_text())
    for (g,i,q,role,points),prev in zip(r.stream(),before,strict=True):
        assert prev['window']==q['window']
        base=prev['base']
        if base:base['body']={int(k):v for k,v in base['body'].items()}
        row={k:prev[k]for k in ('g','window','base','sparse','short_carry_joint')}
        views=[r.observations(mode,g,i,q)for mode in ('split','wide','center')]
        for pad in counts:
            js=schedule(q,base,pad)
            counts[pad]+=len(js)*(4 if base else 2)
            selected=[[obs if j in js and (idx==0 or base) else [] for j,obs in enumerate(view)]for idx,view in enumerate(views)]
            row['pad'+str(pad)]=test(q,selected,base) if js else base
        rows.append(row)
    rows=json.loads(json.dumps(rows))
    print('full',len(rows)*91*4)
    for pad,calls in counts.items():
        k='pad'+str(pad)
        print(k,calls,'changes',sum(row[k]!=row['short_carry_joint'] for row in rows))
    (P/'schedule.json').write_text(json.dumps(rows,separators=(',',':')))

if __name__=='__main__':run()
