"""Measure whether an exit appears repeatedly within the first third of a second."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from continue_path import a,data,travel,perturb,shifted,mirror,direct

def spans(p,b):
    flags=[travel(p,shifted(b,-n))for n in range(9)]
    best=0
    for f in ('fall','high','away'):
        run=0
        for v in flags:
            run=run+1 if f in v else 0
            best=max(best,run)
    return best,sum(bool(v)for v in flags)

def run():
    rows=[]
    for g,i,q,r in data():
        p=r['prior']
        paths=dict(perturb(g,i,q))
        n,k=spans(p,paths['real'])
        for j in range(1,5):r['run'+str(j)]=None if n>=j else p
        r['majority']=None if k>=5 else p
        w=q['window']
        paths.update(mirror=mirror(g,i),wide=direct(g,i,'wide',w['start'],w['stop']),deim=direct(g,i,'deim',w['start'],w['stop']))
        for key,b in paths.items():
            m,v=spans(p,b)
            r[key]=None if m>=3 else p
        r['independent']=None if n>=3 and sum(r[key]is None for key in ('mirror','wide','deim'))>=2 else p
        rows.append(r)
    (P/'sweep.json').write_text(json.dumps(rows,separators=(',',':')))
if __name__=='__main__':
    assert spans(None,{})==(0,0)
    run()
