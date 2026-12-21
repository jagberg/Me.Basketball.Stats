"""Anonymous temporal and spatial placebos on locked Ruzzty schedules."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from measured import a,direct,supported
from aliases import same,ball_series,choose,build,bodies,agree
from functools import lru_cache
C=P.parent/'continuity'

def native(g,i,start):
    d=a.zipped(C/'observations/native140'/g/f'{i:03}.json.gz')
    m=d['meta']
    assert m['index']==i and m['start']==start and len(d['rows'])==91
    out={}
    for f,pts in enumerate(d['rows'],start):
        hit=max(((s,x,y) for k,s,x,y,*_ in pts if k==1 and s>=.30),default=None)
        if hit:out[f]=((hit[1]+m['left'])/1.5,(hit[2]+m['top'])/1.5)
    return out

def score(seq,ball):
    @lru_cache(None)
    def get(j,x,t):return choose(seq[j],ball,x,t)[1]
    offsets=[(0,0),(0,-8),(0,8),(-60,0),(60,0)]
    result=[]
    for x,t in offsets:
        p=get(0,x,t)
        status=0
        if p:
            status=1
            if any(agree(p,get(j,x,t)) for j in (1,2)):
                status=2
                if not any(same(p,get(0,x+dx,t+dt),dt)for dx,dt in offsets[1:]):
                    status=3
                    shifted={u+t:(v+x,w)for u,(v,w)in ball.items()}
                    if agree(p,a.assess(seq[0],shifted)['slow']):status=4
        result.append([status,p['frame']if p else None])
    return result

def run(g,full):
    rows=[]
    for i,paths in enumerate(ball_series(g)):
        data=a.zipped(C/'observations/venue'/g/f'{i:03}.json.gz')
        start,stop=[data['meta'][k]for k in ('start','stop')]
        obs=[(start+j,bodies(raw))for j,raw in enumerate(data['rows'])]
        seq=[build(sub) for sub in (obs,obs[::2],obs[1::2])]
        ball=paths['140'if g in 'WA'else 'fast']
        rf=native(g,i,start) if g in 'WA' else direct(g,i,'wide',start,stop)
        candidates=dict(old=ball,rf=rf)
        if full:
            deim=direct(g,i,'deim',start,stop)
            candidates.update(deim=deim,both=supported(rf,deim))
        rows.append({name:score(seq,path)for name,path in candidates.items()})
    assert len(rows)==dict(S=217,Q=131,A=289,W=173)[g]
    if g in 'SQ':
        old=a.read(C/f'{g}-aliases.json')
        assert [[min(n,3)for n,f in row['old']] for row in rows]==old
    for key in rows[0]:
        print(g,key,*[[sum(r[key][j][0]>=minimum for r in rows) for j in range(5)]for minimum in (1,3,4)])
    (P/f"{g}-{'dual'if full else 'single'}.json").write_text(json.dumps(rows))

if __name__=='__main__':
    assert score([[],[],[]],{})==[[0,None]]*5
    for g in sys.argv[1]:run(g,sys.argv[2]=='dual')
