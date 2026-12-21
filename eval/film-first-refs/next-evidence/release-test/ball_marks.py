"""Use the same marked-frame selection as the prior experiment."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from escape import a,mirror,baseline,direct
from measured import supported,fill
import marks

def paths(g,i,q,names):
    b=baseline(q)
    w=q['window']
    start=round(w['contact']*25)
    m={t:v for t,v in mirror(g,i).items()if t>=start}
    original={t:v for t,v in direct(g,i,'wide',w['start'],w['stop']).items()if t>=start}
    yield 'selected',b
    yield 'normal',original
    yield 'reflected',m
    yield 'agree',supported(original,m)
    yield 'completion',fill(b,m)

if __name__=='__main__':
    marks.variants=paths
    marks.run('ND',[])
