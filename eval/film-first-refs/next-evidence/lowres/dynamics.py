"""Diagnostic only. Estimate the speed change either side of a central crossing."""
from pathlib import Path
from statistics import median
from math import dist
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from crop_score import route

def speed(rows):
    if len(rows)<3 or rows[-1][0]-rows[0][0]<3:return None
    return tuple(median((b[i]-a[i])/(b[0]-a[0]) for j,a in enumerate(rows) for b in rows[j+1:])
                 for i in (1,2))

def signal(rows):
    path=route(rows,.30)
    if not path:return None
    t=path[1]
    points=[(f,x,y) for f,d in rows if t-6<=f<=t+10 for s,x,y,*_ in d[:1]
            if s>=.30 and abs(x)<=1 and -1.6<=y<=1.6]
    if any(b[0]-a[0]>3 or dist(a[1:],b[1:])>.55*(b[0]-a[0]) for a,b in zip(points,points[1:])):return None
    first=speed([q for q in points if q[0]<=t])
    last=speed([q for q in points if q[0]>t])
    if not first or not last or min(first[1],last[1])<=0:return None
    return last[1]<=.75*first[1], abs(first[0])>=.05 and abs(last[0])<=.5*abs(first[0])

def score(game,day):
    refs=sum([json.loads((P.parents[3]/'checks'/f'ruzzty-net{name}.json').read_text())['2026-10-'+day]
              for name in ('','-validation','-challenge')],[])
    base={q['t']:q for q in json.loads((P/f'net-low{game}.json').read_text())}
    rows={r['t']:r['rows'] for r in map(json.loads,(P/f'crop-{game}.jsonl').read_text().splitlines())
          if r['source']=='rim'}
    out=[]
    for t,y in refs:
        if y is None:continue
        hit=route(rows[t],.30)
        b=base[t]['base']
        v=signal(rows[t])
        slow,turn=v if v and b is not False else (False,False)
        flags=dict(cross=bool(hit),qualified=bool(v),slow=slow,turn=turn,either=slow or turn,
                   both=slow and turn,mesh_cross=bool(hit) and b is True,
                   mesh_or_dynamics=(bool(hit) and b is True) or slow or turn)
        out.append((game,t,y,b,flags))
    return out

if __name__=='__main__':
    example=[[i,[[.8,min(.1*i,0),(.18 if i<=0 else .11)*i,.4,.4]]] for i in range(-6,12)]
    assert signal(example)==(True,True)
    assert signal([[i,[[.8,0,.14*i,.4,.4]]] for i in range(-5,11)])==(False,False)
    assert not signal(example[:6])
    data=score('S','08')+score('Q','22')
    assert len(data)==63 and sum(e[2] for e in data)==21
    print('rule, Spars true/false, Dolphins true/false, additional true/false, total true/false')
    for rule in data[0][4]:
        calls=[e for e in data if e[4][rule]]
        def rate(group):
            y=sum(r[2] for r in group)
            return (y,len(group)-y)
        print(rule,*(rate([r for r in calls if r[0]==k]) for k in 'SQ'),
              rate([r for r in calls if r[3] is None]),rate(calls))
