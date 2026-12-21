"""Restrict an ambiguous basket vote to independently nominated rim windows."""
import sys,json
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path[:0]=[str(P.parents[1]/'route-720'),str(P.parents[3])]
import direction
from direction import fusion,np

def segment(t,interval):
    if interval is None:return None
    return -1 if t<interval[0] else 1 if t>interval[1] else None

def votes(base):
    def load(s):return json.loads(base.with_suffix(s).read_bytes())
    rims=load('.rim.json')
    linked=load('.linked.json')
    with np.load(base.with_suffix('.lift.npz')) as z:people=z['people']
    groups=fusion.index(people[people[:,1]>.41])
    rows={}
    for q in load('.proposals.json'):
        t=q['t']
        matches=[r for r in rims if .35<=r['t']-t<=2.1 and abs(r['hoop'][0]-480)>90]
        if len(matches)!=1 or q['present']<7 or (fusion.motion(q,groups) or 0)<.105:continue
        if not any(abs(x['t']-t)<1 and x['strength']>=.7 for x in linked):continue
        r=matches[0]
        rows[t]=(r['t'],int(np.sign(r['hoop'][0]-480)))
    return rows

def fallback(t,anchors,interval,rows):
    half=segment(t,interval)
    if not half or t not in rows:return None
    obs={r:s for v,(r,s) in rows.items() if segment(v,interval)==half and segment(r,interval)==half}
    if len(obs)<3 or len(set(obs.values()))!=1 or rows[t][0] not in obs:return None
    side=rows[t][1]
    seen=False
    for event in anchors:
        if event['made'] is None:continue
        group=segment(event['t'],interval)
        if not group or (event['hoop'][0]-480)*side*half*group<90:return None
        if group==half and event.get('rim') in obs:seen=True
    return side if seen else None

def install():
    previous=fusion.process
    original=fusion.direction
    def process(base):
        rows=votes(base)
        def choose(t,duration,anchors,interval=None):
            first=original(t,duration,anchors,interval)
            if first is not None:return first
            return fallback(t,anchors,interval,rows)
        fusion.direction=choose
        try:return previous(base)
        finally:fusion.direction=original
    fusion.process=process

if __name__=='__main__':
    rows={k:(k+1,1) for k in [20,40,60]}
    a=[dict(t=20,rim=21,made=False,hoop=[660,120])]
    assert fallback(40,a,(10,15),rows)==1
    assert fallback(40,[],(10,15),rows) is None
    assert fallback(40,a,(38,42),rows) is None
    assert fallback(40,a,(10,15),dict(rows)|{60:(61,-1)}) is None
    assert fallback(40,a,(10,15),dict(rows)|{60:(41,1)}) is None
    assert fallback(40,a+[dict(a[0],hoop=[260,120])],(10,15),rows) is None
    print('ok')
