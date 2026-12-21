"""Export addresses only. Never send coordinates, labels or verdicts to a model."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'release-test'))
from escape import data,a
from judge import sheets
windows={}
jobs={}
for g,i,q,r in data():
    k=g+str(i);w=windows[k]=q['window']
    jobs[k]=set()
    p=r['prior']
    if p and sum(v[3]for v in p['body'].values())<=2:
        jobs[k].update(range(p['frame'],min(w['stop'],p['frame']+21)))
marks=[]
for file in sheets.values():
    for r in a.read(file)['windows']:
        g={'29Nov':'N','06Dec':'D'}[r['game']]
        k=min((k for k in windows if k[0]==g),key=lambda k:abs(windows[k]['contact']-r['contact']))
        w=windows[k]
        if abs(w['contact']-r['contact'])>1.5 or w['rim_x']!=r['rim']:continue
        for t,xy,*rest in r['marks']:
            f=round(t*25)
            if xy and round(w['contact']*25)<=f<w['stop']:
                marks.append((k,f,xy))
                jobs[k].add(f)
assert len(marks)==400
(P/'marks.json').write_text(json.dumps(marks))
(P/'jobs.json').write_text(json.dumps({k:sorted(v) for k,v in jobs.items()if v}))
print(sum(map(len,jobs.values())))
