"""Test whether a weak intermittent head match precedes a continuing flight."""
from pathlib import Path
from math import dist,hypot
from statistics import median
import json,sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from challenge import a,focused,parse,perturb
from contacts import opportunities

def test(views,ball,p):
    if not p:return None,None
    t=p['frame']
    h=median(v[2]for v in p['body'].values())
    head=p['body'][t][:2]
    speed=a.phase(ball,t,5,11)
    weak=p['observed']<=2 and speed and hypot(*speed)>.04*h
    possible=[]
    for j,seq in enumerate(views):
        for q in opportunities(seq,ball):
            f=q['frame']
            if not t-9<=f<=t+20:continue
            possible.append((j,q))
    early=late=None
    for j,r in sorted(possible,key=lambda x:x[1]['frame']):
        f=r['frame']
        if not any(j!=k and a.agree(r,s)for k,s in possible):continue
        if f<=t-4 and r['impulse']and not r['fall']and not early:early=r
        if weak and f>=t+10 and not late and dist(head,r['body'][f][:2])>=.30*h:
            if any(abs(s['frame']-t)<=3 for _,s in possible):continue
            if not all(u in ball for u in range(t+5,f)):continue
            late=r
    return early,late

def main():
    rows=[]
    for (g,i,q,row),old in zip(a.inputs(),a.read(P/'stable.json'),strict=True):
        assert row['window']==old['window']
        p=row['prior']=parse(old['full'])
        if p:
            views=[a.observations(g,i,v,q['window']['start'])for fn in (a.views,focused)for v in fn(g,i)]
        for k,path in perturb(g,i,q):
            early,late=test(views,path,p)if p else (None,None)
            row[k]=late or p
            if k=='real':row['earlier']=early or p
        rows.append(row)
    for k in rows[0]:
        if k not in ('g','window','base','sparse','previous','prior'):print(k,sum(x[k]!=x['prior']for x in rows))
    (P/'flight.json').write_text(json.dumps(rows,separators=(',',':')))

if __name__=='__main__':
    assert test([],{},None)==(None,None)
    main()
