"""Use visible continuation to challenge the apparent catch."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from escape import data,baseline,motion,median,shifted,a,mirror,direct
from challenge import perturb

def travel(p,b,bridge=False):
    if not p or sum(v[3]for v in p['body'].values())>2:return set()
    flags=motion(p,b,bridge)
    t=p['frame']
    x,y,h,_=p['body'][t]
    beyond=[b[f]for f in range(t+16,t+21)if f in b]
    if 'fall'in flags and (len(beyond)<4 or median(v for u,v in beyond)<y+.3*h):
        flags.remove('fall')
    return flags

def run(extra):
    rows=[]
    for g,i,q,r in data():
        p=r['prior']
        paths=dict(perturb(g,i,q))
        trial={key:travel(p,b)for key,b in paths.items()}
        flags=trial['real']
        for k,f in trial.items():r[k]=None if f else p
        for k in ('high','away','fall'):r['no_'+k]=None if flags-{k}else p
        small=[trial[k] for k in ('east','west','up','down','ahead','delay')]
        r['majority']=None if any(sum(f in votes for votes in small)>=4 for f in flags)else p
        r['all']=None if any(all(f in votes for votes in small)for f in flags)else p
        if extra:
            w=q['window']
            views=[direct(g,i,k,w['start'],w['stop'])for k in ('wide','deim')]+[mirror(g,i)]
            seen=[travel(p,b)for b in views]
            r['direct']=None if any(flags & v for v in seen)else p
            r['stable_direct']=None if not r['majority']and not r['direct']else p
            for n,path in enumerate(views):
                b=paths['real']
                corroborated={t:v for t,v in b.items()if t in path and a.dist(v,path[t])<=12}
                r[f'witness{n}']=None if any(sum(u in corroborated for u in range(p['frame']+2,p['frame']+16))>=8 for f in flags)else p
        rows.append(r)
    (P/('witness.json'if extra else 'continued.json')).write_text(json.dumps(rows,separators=(',',':')))

if __name__=='__main__':
    assert not travel(None,{})
    run('--extra'in sys.argv)
