"""Test direct wrist arrivals, overlapping people and later downward escape."""
from pathlib import Path
import sys,math,json
from statistics import median
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import impulse as a
from math import dist,hypot

def focused(g,i):
    d=a.zipped(P/'measurements/focus'/g/f'{i:03}.json.gz')
    return [[d['views'].get(str(j),[[],[],[]])[k] for j in range(91)] for k in range(3)]

def acceleration(path,t):
    before=a.phase(path,t,-6,0)
    after=a.phase(path,t,0,6)
    if before is None or after is None:return None
    return (dist(before,after),hypot(*before),hypot(*after))

def falling(path,t,h):
    if t not in path:return False
    fall=[(f,path[f][1])for f in range(t,t+23) if f in path]
    if len(fall)<7:return False
    peak=max(fall,key=lambda z:z[1])
    if peak[1]-path[t][1]<.85*h:return False
    down=[v for v in fall if v[0]<=peak[0]]
    if any(v[0]-u[0]>3 for u,v in zip(down,down[1:])):return False
    if any(v[1]<u[1]-.1*h for u,v in zip(down,down[1:])):return False
    return any(y<peak[1]-.2*h for f,y in fall if peak[0]<f<=peak[0]+5)

def opportunities(seq,path):
    for k,tr in enumerate(seq):
        h=median(o[3]for o in tr.values())
        points=a.contacts(tr,path)
        for j,(t,side,off)in enumerate(points):
            around=[f for f,_,_ in points[j:] if f<=t+6]
            if len(around)<2:continue
            last=around[-1]
            velocity=acceleration(path,t)
            impulse=bool(velocity and velocity[0]>.035*h and velocity[1]>.035*h and velocity[2]<velocity[1])
            support=sum(any(p[2]>=.3 and dist(p[:2],path[f])<.15*h for p in tr[f][4][5:7])
                        for f in around)
            if support<2:continue
            score=support+int(impulse)*2+min(2,(last-t)/2)
            yield dict(track=k,frame=t,last=last,observed=support,impulse=impulse,score=score,fall=falling(path,t,h),
                       body={f:[*v[0],v[3],True]for f,v in tr.items() if t<=f<=last})

def first(events,corner=False):
    candidates=[q for q in events if not q['fall'] and (q['impulse'] if corner else q['observed']>=3)]
    if not candidates:return None
    start=min(p['frame'] for p in candidates)
    group=sorted((p for p in candidates if p['frame']<=start+3),key=lambda p:(-p['score'],p['frame']))
    best=group[0]
    if any(x['track']!=best['track'] and x['score']>=best['score']-1 for x in group):return None
    return best

def alternatives(tracks,ball):
    out={}
    for corner,key in [(False,'wrist'),(True,'corner')]:
        nominations=[first(list(opportunities(seq,ball)),corner)for seq in tracks]
        out[key]=nominations[0]
        out[key+'_pair']=next((p for i,p in enumerate(nominations)if any(a.agree(p,q)for q in nominations[i+1:])),None)
    return out

def baseline(q,path='long'):
    w=q['window']
    return {w['start']+j:tuple(p[0][1:]) for j,p in enumerate(q['query'][path])if p and w['start']+j>=round(w['contact']*25)}

def run(mode):
    rows=[]
    for g,i,q,row in a.inputs():
        w=q['window']
        raw=focused(g,i)if mode=='focus'else a.views(g,i)
        seq=[a.observations(g,i,r,w['start'])for r in raw]
        ball=baseline(q)
        for label,x,f in [('real',0,0),('left',-60,0),('right',60,0),('early',0,-8),('late',0,8)]:
            shifted={t+f:(u+x,v)for t,(u,v)in ball.items()}
            for key,p in alternatives(seq,shifted).items():row[label+'_'+key]=p
        rows.append(row)
    (P/(mode+'.json')).write_text(json.dumps(rows,separators=(',',':')))

if __name__=='__main__':
    sample={j:(0,100-abs(j-11)*10)for j in range(20)}
    assert falling(sample,0,100)
    assert not falling(sample,10,100)
    assert not falling({t:v for t,v in sample.items()if t not in [3,4,5]},0,100)
    assert not first([])
    run(sys.argv[1])
