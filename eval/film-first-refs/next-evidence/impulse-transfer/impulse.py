"""Frame-timed measurements of deceleration near visible wrists. No film labels."""
from pathlib import Path
import json,sys,gzip
from math import dist,hypot
from statistics import median
from collections import defaultdict
P=Path(__file__).resolve().parent
C=P.parent/'continuity'
sys.path.insert(0,str(C))
from pose_lineage import build,bodies,agree
from carry import contacts

def read(file):return json.loads(file.read_bytes())
def zipped(file):
    with gzip.open(file)as fp:return json.load(fp)

def line(pts):
    """Median component slope at intervals of at least two frames."""
    slopes=[((x2-x)/(t2-t),(y2-y)/(t2-t)) for t,(x,y) in pts for t2,(x2,y2)in pts if t2-t>=2]
    if not slopes:return None
    return tuple(median(v)for v in zip(*slopes))

def phase(ball,t,lo,hi):
    pts=[(f,ball[f])for f in range(t+lo,t+hi+1) if f in ball]
    if len(pts)<4 or pts[-1][0]-pts[0][0]<4 or any(b[0]-a[0]>2 for a,b in zip(pts,pts[1:])):return None
    return line(pts)

def segments(track,ball):
    scale=median(obs[3]for obs in track.values())
    arrivals=contacts(track,ball)
    for j,(t,wrist,off)in enumerate(arrivals):
        pts=[]
        for f,k,p in arrivals[j:]:
            if f-t>9 or (pts and f-pts[-1][0]>2):break
            pts.append((f,k,p))
            if f-t>=5 and len(pts)>=4:break
        if len(pts)<4 or pts[-1][0]-t<5:continue
        end=pts[-1][0]
        incoming=phase(ball,t,-6,0)
        outgoing=phase(ball,t,0,6)
        same=[(u,offset)for u,side,offset in pts if side==wrist]
        wrist_slope=line(same)
        steady=len(same)>=3 and wrist_slope and hypot(*wrist_slope)<=.025 and max(dist(off,p)for u,p in same)<=.13
        change=None
        if incoming and outgoing:
            change=dist(incoming,outgoing)/scale
        slowed=bool(change and change>.035 and hypot(*outgoing)<.8*hypot(*incoming))
        yield dict(frame=t,last=end,observed=len(pts),change=change,slowed=slowed,
                   steady=bool(steady),body={u:[*v[0],v[3],True]for u,v in track.items() if t<=u<=end})

def assess(seq,ball):
    candidates=[(k,p) for k,tr in enumerate(seq)for p in segments(tr,ball)]
    candidates.sort(key=lambda x:x[1]['frame'])
    results={}
    for name in ('close','slow','motion','clear'):
        valid=[(i,p)for i,p in candidates if (name=='close' or p['slowed'])and
               (name in ('close','slow')or p['steady'])]
        result=None
        if valid:
            k,p=valid[0]
            competing=any(i!=k and r['frame']<=p['last'] for i,r in (candidates if name=='clear'else valid))
            if not competing:result=p
        results[name]=result
    return results

def views(g,i):
    return [zipped(C/'observations'/mode/g/f'{i:03}.json.gz')['rows']for mode in ('split','wide','center')]

def observations(g,i,raw,start):
    return build([(j+start,bodies(row)) for j,row in enumerate(raw)])

def inputs():
    old=iter(read(C/'pair.json'))
    for g in 'ND':
        for i,q in enumerate(read(P.parents[1]/'ball-study'/'joint'/f'{g}.json')):
            a=next(old)
            assert a['g']==g and a['window']==q['window']
            yield g,i,q,dict(g=g,window=q['window'],base=a['base'],sparse=a['sparse'],previous=a['short_carry_joint'])
    assert next(old,None) is None

def main():
    rows=[]
    for g,i,q,row in inputs():
        w=q['window']
        raw=zipped(C/'observations/split'/g/f'{i:03}.json.gz')['rows']
        seq=observations(g,i,raw,w['start'])
        for name,dx,dt in [('real',0,0),('left',-60,0),('right',60,0),('early',0,-8),('late',0,8)]:
            ball={w['start']+j+dt:(p[0][1]+dx,p[0][2])for j,p in enumerate(q['query']['long']) if p and w['start']+j>=round(w['contact']*25)}
            for method,decision in assess(seq,ball).items():row[name+'_'+method]=decision
        rows.append(row)
    assert len(rows)==227
    (P/'screen.json').write_text(json.dumps(rows,separators=(',',':')))
if __name__=='__main__':
    assert phase({t:(3*t,t)for t in range(6)},0,0,5)==(3,1)
    assert phase({t:(3*t,t)for t in [0,1,4,5]},0,0,5) is None
    assert not any(assess([],{}).values())
    main()
