"""Score the frozen endpoint veto after each full run."""
import sys
from pathlib import Path
from math import dist
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from endpoint import drop
from outcomes import HOME,score_positions,read

def point(r):
    x,y,w,h=r['box']
    return (4*x/3,4*(y-.1*h)/3)
for k in ['S','Q','rs-repeat','rq-recover','j2-paired','j9-recover']:
    d=HOME/f'run163-{k}' if len(k)==1 else Path((P/f'fresh-{k}.log').read_text().splitlines()[0].split()[1])
    assert d.parent==HOME
    rows=read(d/'proxy.linked.json')
    lost=set(drop(rows))
    kept=[r for r in rows if r['t'] not in lost]
    calls=[q for q in read(d/'analysis.json')['events'] if q['type'] in ('FG','FT') and q['made'] is not None]
    affected=[q['t'] for q in calls if any(abs(q['t']-t)<=2 for t in lost)]
    print(k,len(rows),'dropped',len(lost),'near shots',affected)
    if k.startswith('j'):continue
    g=k if len(k)==1 else k[1].upper()
    day='08' if g=='S' else '22'
    marks=sum([read(P.parents[3]/'checks'/f'ruzzty-{key}.json')['2026-10-'+day]
           for key in ['positions','positions-validation','positions-extra','spaced']],[])
    native={r['t']:point(r) for r in read(HOME/f'run163-{g}'/'proxy.linked.json')}
    if len(k)>1:
        offsets=[dist(point(r),native[r['t']]) for r in rows if r['t'] in lost and r['t'] in native]
        print('native near/far/no comparison',sum(v<=45 for v in offsets),sum(v>45 for v in offsets),len(lost)-len(offsets))
    for z in (rows,kept):print(score_positions(marks,z)['counts'])
