"""Overlapping short observations around an existing proposed onset."""
from pathlib import Path
from math import dist,hypot
from statistics import median
import json,sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from contacts import a,focused,baseline,falling

def attempt(seq,ball,t):
    claims=[]
    for k,tr in enumerate(seq):
        pts=[f for f,_,_ in a.contacts(tr,ball)if t-2<=f<=t+4]
        if len(pts)<2 or pts[1]-pts[0]>2:continue
        f=pts[0]
        h=median(p[3]for p in tr.values())
        around=[u for u in tr if f-3<=u<=f+5]
        if len(around)<5 or min(around)>=f or max(around)<f+2:continue
        pre=a.line([(u,ball[u])for u in range(f-5,f+1)if u in ball])
        after=[(u,ball[u])for u in range(f,f+6)if u in ball]
        post=a.line(after)
        if not pre or not post or len(after)<4 or after[-1][0]-f<3:continue
        if hypot(*pre)<.035*h or hypot(*post)>.80*hypot(*pre) or dist(pre,post)<.025*h:continue
        if falling(ball,f,h):continue
        if sum(u in tr and dist(pt,tr[u][0])<=.65*h for u,pt in after)<3:continue
        body={u:[*tr[u][0],h,True]for u in tr if f<=u<=after[-1][0]}
        claims.append(dict(frame=f,last=max(body),body=body,observed=len(pts)))
    return claims[0] if len(claims)==1 else None

def agree(claims):
    votes=[p for p in claims if p]
    if len(votes)<2:return None
    if any(not a.agree(votes[0],p)for p in votes[1:]):return None
    return max(votes,key=lambda p:len(p['body']))

def alternative(tracks,ball,prior):
    if not prior:return None
    support=agree([attempt(seq,ball,prior['frame'])for seq in tracks])
    if not support:return None
    if abs(prior['frame']-support['frame'])>3:return None
    return support

def arbitrate(original,new):
    if not new:return original
    shared=[dist(pt[:2],original['body'][k][:2])for k,pt in new['body'].items()if k in original['body']]
    return new if len(shared)>=2 and median(shared)>12 else original

def parse(p):
    return dict(p,body={int(f):v for f,v in p['body'].items()})if p else None

def run():
    rows=[]
    for (g,i,q,row),r in zip(a.inputs(),a.read(P/'review-split.json'),strict=True):
        assert r['window']==q['window']
        p=parse(r['real'])
        row['reconciled']=p
        if p:
            start=q['window']['start']
            seq=[a.observations(g,i,v,start)for v in focused(g,i)]
            ball=baseline(q)
        for mode,dx,dt in [('real',0,0),('early',0,-8),('late',0,8),('left',-60,0),('right',60,0),('small',3,0),('reverse',-3,0)]:
            candidate=alternative(seq,{t+dt:(x+dx,y)for t,(x,y) in ball.items()},p)if p else None
            row[mode]=arbitrate(p,candidate)
            if mode=='real':row['standalone']=candidate
        rows.append(row)
    (P/'rescue.json').write_text(json.dumps(rows,separators=(',',':')))

if __name__=='__main__':
    assert agree([None,None])is None
    assert arbitrate(None,None)is None
    run()
