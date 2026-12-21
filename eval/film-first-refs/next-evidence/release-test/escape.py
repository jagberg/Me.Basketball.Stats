"""Challenge sparse links using measured post-contact ball travel only."""
from pathlib import Path
from math import dist,hypot
from statistics import median
import sys,json
P=Path(__file__).resolve().parent
I=P.parent/'impulse-transfer'
sys.path.insert(0,str(I))
from challenge import a,baseline,parse
from measured import direct

def data():
    for (g,i,q,row),ref in zip(a.inputs(),a.read(I/'confirmed.json'),strict=True):
        assert g==ref['g'] and row['window']==ref['window'] and row['previous']==ref['previous']
        row['prior']=parse(ref['live'])
        yield g,i,q,row

def motion(p,b,bridge=False):
    t=p['frame']
    h=median(v[2]for v in p['body'].values())
    head=p['body'][t]
    pts=[(f,b[f])for f in range(t+2,t+16)if f in b]
    if len(pts)<10 or pts[0][0]>t+4 or pts[-1][0]<t+13:return set()
    seen=False
    for j,((f,q),(u,z)) in enumerate(zip(pts,pts[1:])):
        if dist(q,z)>.18*h*(u-f):return set()
        if u-f<=2:continue
        if not bridge or seen or u-f>3:return set()
        seen=True
        before=a.line(pts[max(0,j-3):j+1])
        after=a.line(pts[j+1:j+5])
        measured=tuple((v-w)/(u-f)for w,v in zip(q,z))
        if not any(s and dist(s,measured)<.04*h for s in (before,after)):return set()
    x,y=pts[-1][1]
    flags=set()
    if min(q[1]for f,q in pts)<head[1]-.20*h and y<head[1] and abs(x-head[0])>.35*h:flags.add('high')
    start=a.line(pts[:6])
    end=a.line(pts[-6:])
    if end[1]>.04*h and end[1]-start[1]>.02*h and y-head[1]>.20*h:flags.add('fall')
    if abs(end[0])>.04*h and abs(x-head[0])>.40*h:flags.add('away')
    return flags

def mirror(g,i):
    d=a.zipped(P/'numeric'/g/f'{i:03}.json.gz')
    m=d['meta']
    assert len(d['rows'])==m['end']-m['start']
    return {f:tuple(max(balls)[1:])for f,(balls,_)in enumerate(d['rows'],m['start'])if balls and max(balls)[0]>=.30}

def shifted(b,n):return {t+n:v for t,v in b.items()}

def run(dual):
    rows=[]
    for g,i,q,r in data():
        b=baseline(q)
        p=r['prior']
        sparse=p and sum(v[3]for v in p['body'].values())<=2
        flags=motion(p,b) if sparse else set()
        for f in ('high','fall','away'):
            r[f]=None if f in flags else p
        r['any']=None if flags else p
        for k,n in [('early',-8),('late',8)]:
            r[k]=None if sparse and motion(p,shifted(b,n))else p
        if dual:
            w=q['window']
            for k,path in [('mirror',mirror(g,i)),('wide',direct(g,i,'wide',w['start'],w['stop'])),('deim',direct(g,i,'deim',w['start'],w['stop']))]:
                other=motion(p,path)if sparse else set()
                r[k]=None if other else p
                r[k+'_agree']=None if flags & other else p
        rows.append(r)
    (P/('dual.json'if dual else 'escape.json')).write_text(json.dumps(rows,separators=(',',':')))

if __name__=='__main__':
    test=dict(frame=0,body={0:[0,100,100,True]})
    assert not motion(test,{}) and not motion(test,{t:(0,101) for t in range(20)})
    assert 'high' in motion(test,{t:(4*t,70)for t in range(20)})
    run('--dual'in sys.argv)
