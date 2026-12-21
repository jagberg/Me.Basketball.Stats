"""Bound focused pose work by evidence in the earlier split-view computation."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from challenge import a,parse,focused,perturb
from contacts import alternatives
from reconcile import compare
from rescue import alternative,arbitrate
from vanish import candidates,propose
from stable import small

def preliminary(split,q,prior):
    for k,b in perturb(None,None,q):
        if k not in ['real']+small:continue
        if prior:
            pair=alternatives(split,b)
            later,same=compare(b,prior,pair['wrist_pair'],pair['corner_pair'])
            yield k,b,later or same or prior
        else:yield k,b,None

def schedule(split,trials,start,radius):
    times=set()
    for k,b,p in trials:
        if p:times.add(p['frame'])
        else:
            for seq in split:
                times.update(r['exit']for r in candidates(seq,b))
    return {u-start for t in times for u in range(t-radius,t+radius+1)}

def final(split,narrow,trials,prior,stop):
    results={}
    for k,b,p in trials:
        if p:result=arbitrate(p,alternative(narrow,b,p))
        else:
            result=propose([split,narrow],b)
            if result and result['exit']>=stop-4:result=None
        results[k]=result
    p=results['real']
    return p if sum(a.agree(p,results[k])for k in small)>len(small)/2 else prior

def run(radii,live):
    rows=[]
    counts={}
    schedules={r:dict(N=[],D=[])for r in radii}
    for (g,i,q,row),ref in zip(a.inputs(),a.read(P/'stable.json'),strict=True):
        assert q['window']==ref['window']
        start=q['window']['start']
        prior=parse(row['previous'])
        split=[a.observations(g,i,v,start)for v in a.views(g,i)]
        trials=list(preliminary(split,q,prior))
        dense=a.zipped(P/'measurements/focus'/g/f'{i:03}.json.gz')['views']
        row['target']=parse(ref['small'])
        for r in radii:
            keep=schedule(split,trials,start,r)
            views={int(f):v for f,v in dense.items()if int(f)in keep}
            schedules[r][g].append(sorted(views))
            if live:
                data=a.zipped(P/f'measurements/bounded{r}'/g/f'{i:03}.json.gz')
                assert data['window']==q['window']
                actual={int(f):v for f,v in data['views'].items()}
                assert sorted(actual)==sorted(views)
                counts[g,'different']=counts.get((g,'different'),0)+sum(views[f]!=actual[f]for f in views)
                views=actual
            counts[g,r]=counts.get((g,r),0)+3*len(views)
            tracks=[a.observations(g,i,[views[j][k]if j in views else []for j in range(91)],start)for k in range(3)]
            row[str(r)]=final(split,tracks,trials,prior,q['window']['stop'])
        rows.append(row)
    print(counts)
    for r in radii:
        delta=[(x['g'],x['window']['contact']) for x in rows if x['target']!=x[str(r)]]
        print(r,len(delta),delta[:8])
        if not live:(P/f'schedule{r}.json').write_text(json.dumps(schedules[r]))
    (P/('live.json'if live else 'selective.json')).write_text(json.dumps(rows,separators=(',',':')))
if __name__=='__main__':
    assert schedule([],[],1,8)==set()
    run([int(v)for v in sys.argv[2:]],sys.argv[1]=='live')
