"""Re-evaluate all three replacement routes with a common counterfactual path."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from rescue import a,parse,arbitrate,alternative,baseline,focused
from contacts import alternatives
from reconcile import compare

def proposals(split,focus,prior,path):
    if not prior:return None
    pair=alternatives(split,path)
    later,same=compare(path,prior,pair['wrist_pair'],pair['corner_pair'])
    p=later or same or prior
    return arbitrate(p,alternative(focus,path,p))

def perturb(g,i,q):
    path=baseline(q)
    for key,x,y,t in [('real',0,0,0),('left',-60,0,0),('right',60,0,0),('early',0,0,-8),('late',0,0,8),
                      ('east',3,0,0),('west',-3,0,0),('up',0,-3,0),('down',0,3,0),('ahead',0,0,-1),('delay',0,0,1)]:
        yield key,{f+t:(u+x,v+y)for f,(u,v)in path.items()}
    for n in range(5):
        yield f'skip{n}',{f:p for f,p in path.items()if f%5!=n}
    edge=round(q['window']['contact']*25)+q['window']['stop']-1
    yield 'reflection',{edge-f:p for f,p in path.items()}

def replay(variants,name):
    rows=[]
    for (g,i,q,row),ref in zip(a.inputs(),a.read(P/'rescue.json'),strict=True):
        assert row['window']==ref['window']
        prior=parse(row['previous'])
        if prior:
            split,focus=([a.observations(g,i,v,q['window']['start'])for v in views(g,i)]for views in (a.views,focused))
        for k,path in variants(g,i,q):
            row[k]=proposals(split,focus,prior,path)if prior else None
        assert row['real']==parse(ref['real'])
        rows.append(row)
    (P/name).write_text(json.dumps(rows,separators=(',',':')))
    for k in rows[0]:
        if k in ('g','window','base','sparse','previous'):continue
        print(k,sum(parse(r[k])!=parse(r['previous']) for r in rows),sum(r[k]!=r['real']for r in rows))

if __name__=='__main__':replay(perturb,'challenge.json')
