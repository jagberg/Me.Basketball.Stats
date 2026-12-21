"""Score frozen post-exit signals after extraction."""
import sys,json
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from dynamics import score
rows=json.loads((P/'residual.json').read_bytes())
refs=score('S','08')+score('Q','22')
assert len(refs)==63
for key in ['delta','flow','both']:
    tests=[]
    for g,t,y,base,flags in refs:
        if not flags['cross']:continue
        measurement,=[v['test'] for v in rows['r'+g.lower()] if v['t']==t]
        tests.append((g,t,y,base,measurement))
    assert len(tests)==23
    calls=[v for v in tests if v[3] is not False and v[4] and v[4][key]>=4]
    print(key,'measured',sum(bool(v[4]) for v in tests),'true/false',sum(v[2] for v in calls),sum(not v[2] for v in calls),
          'new',[(g,t,y) for g,t,y,b,_ in calls if b is None])
for k,r in rows.items():
    if k.startswith('lift-'):print(k,r)
