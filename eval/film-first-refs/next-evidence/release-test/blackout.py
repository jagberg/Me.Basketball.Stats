"""Distinguish source loss from selector loss."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from arc import travel,arc,fill,direct,data
from escape import baseline,shifted

def test(p,path):return None if travel(p,path,True)or arc(p,path)else p

def run():
    rows=[]
    for g,i,q,r in data():
        b=baseline(q)
        p=r['prior']
        w=q['window']
        other=direct(g,i,'wide',w['start'],w['stop'])
        r['raw']=test(p,b)
        for j in range(20):
            sub={f:v for f,v in b.items()if not p or f-p['frame'] not in (j,j+1)}
            r[f'gap{j}']=test(p,sub)
            r[f'fill{j}']=test(p,fill(sub,other))
        for n in [-16,-8,8,16]:r[str(n)]=test(p,shifted(b,n))
        rows.append(r)
    (P/'blackout.json').write_text(json.dumps(rows,separators=(',',':')))
if __name__=='__main__':run()
