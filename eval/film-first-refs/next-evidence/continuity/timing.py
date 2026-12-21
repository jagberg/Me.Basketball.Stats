"""Measure coverage on previously frozen reach examples. No names or event credit."""
import sys,json
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parent
F=P.parents[1]
sys.path[:0]=[str(P),str(F/'custody')]
from score_reach import read
from judge import sheets

def check(path):
    data=json.loads(path.read_text())
    groups={g:[x for x in data if x['g']==g] for g in 'ND'}
    times=[(x['game'],x['contact'])for p in sheets.values() for x in json.loads(p.read_text())['windows']]
    entries=[]
    for r in read():
        q=r['proposal']
        game=q['g']
        d=groups[game][q['i']]
        t=q['t']
        assert d['window']['start']<=t<d['window']['stop']
        apart=all(abs(t/25-c)>7 for g,c in times if g=={'D':'06Dec','N':'29Nov'}[game])
        hits=[k for k,p in d.items()if k not in ('window','g')and p and -3<=p['frame']-t<=10]
        entries.append(dict(g=game,t=t,kind=r['s'],apart=apart,hits=hits))
    assert len(entries)==96 and Counter(x['kind']for x in entries)==dict(H=78,L=5,U=8,X=5)
    for scope in ('all','apart'):
        selected=[x for x in entries if scope=='all' or x['apart']]
        print(scope,Counter(x['kind']for x in selected))
        for k in data[0]:
            if k not in ('window','g'):print(k,Counter(x['kind'] for x in selected if k in x['hits']))
    path.with_suffix('.timing.json').write_text(json.dumps(entries,indent=1))

if __name__=='__main__':check(P/sys.argv[1])
