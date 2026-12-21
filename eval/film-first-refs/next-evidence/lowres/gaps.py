"""Check an agreement-only fallback where the primary research stream abstained."""
from pathlib import Path
import sys
from math import dist
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from outcomes import HOME,ev,read,measure,score_positions

def fill(primary,saved,alternate):
    old={q['t']:q for q in saved}
    use={q['t']:q for q in primary}
    joint={q['t']:q for q in alternate if q['t'] in old and q['row']==old[q['t']]['row'] and
           min(q['strength'],old[q['t']]['strength'])>=.7}
    for t,r in joint.items():
        if sum(j in joint for j in range(t-3,t+4))>=3:use.setdefault(t,r)
    return [use[t] for t in sorted(use)]

if __name__=='__main__':
    a=[dict(t=t,row=0,strength=.9) for t in range(3)]
    primary=[dict(a[1],row=1)]
    assert fill(primary,a,a)==[a[0],primary[0],a[2]]
    assert fill(primary,a,a[:-1])==primary and not fill([],a,[])
    for g,prior,trial,idx in [('S','ae7087c712','rs-repeat',1),('Q','04978b33b8','rq-recover',0)]:
        before=HOME/('research-20261219T015127Z-'+prior)
        after=Path((P/f'fresh-{trial}.log').read_text().splitlines()[0].split()[1])
        assert after.parent==HOME
        old=read(before/'proxy.linked.json')
        primary=read(after/'proxy.linked.json')
        other=read(P/f'links-reject{idx}expand0-r{g.lower()}.json')['linked']
        import numpy as np
        with np.load(before/'proxy.npz') as b,np.load(after/'proxy.npz') as c:
            assert np.array_equal(b['people'],c['people'])
        combined=fill(primary,old,other)
        native={q['t']:q for q in read(HOME/f'run163-{g}'/'proxy.linked.json')}
        def point(q):
            x,y,w,h=q['box']
            return x*4/3,(y-.1*h)*4/3
        extra=[q for q in combined if q['t'] not in {r['t'] for r in primary}]
        diff=[dist(point(q),point(native[q['t']])) for q in extra if q['t'] in native]
        print(g,'additional close, far, no comparison',sum(d<=45 for d in diff),sum(d>45 for d in diff),len(extra)-len(diff))
        for stream in (primary,combined):print(g,measure(g,stream,ev.rows(g)[0]))
