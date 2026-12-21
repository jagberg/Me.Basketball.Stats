"""Schedule both sets of extra views from automatic prior and ball detections."""
from pathlib import Path
from statistics import median
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from selective import a,parse,preliminary,schedule,final,small,perturb,focused
from contacts import falling,baseline
from dense import layouts

def initial(q,prior,radius):
    w=q['window']
    b=baseline(q)
    if prior:
        t=prior['frame']
        h=median(v[2]for v in prior['body'].values())
        extra=35 if any(falling(ball,t,h)for k,ball in perturb(None,None,q)if k in ['real']+small) else 0
        return {u-w['start'] for u in range(t-radius,t+radius+extra+1)if w['start']<=u<w['stop']}
    exits=[f for f in b if not any(u in b for u in range(f+1,f+5))and sum(u in b for u in range(f-5,f))>=3 and f<w['stop']-3]
    return {u-w['start'] for f in exits for u in range(f-radius,f+radius+1)if w['start']<=u<w['stop']}

def decision(p):
    if p:return dict(p,body={k:[v[0],v[1],v[3]]for k,v in p['body'].items()})

def solve(g,i,q,p,radius,extract):
    start=q['window']['start']
    def tracks(raw):return [a.observations(g,i,v,start)for v in raw]
    first=initial(q,p,radius)
    split=tracks(extract(first,False))
    trials=list(preliminary(split,q,p))
    narrow=tracks(extract(schedule(split,trials,start,8),True))
    return final(split,narrow,trials,p,q['window']['stop'])

def run():
    rows=[]
    counts={}
    for (g,i,q,row),ref in zip(a.inputs(),a.read(P/'stable.json'),strict=True):
        assert row['window']==ref['window']
        raw=a.views(g,i)
        tight=focused(g,i)
        valid=set(map(int,a.zipped(P/'measurements/focus'/g/f'{i:03}.json.gz')['views']))
        row['target']=parse(ref['small'])
        for r in (8,12,20):
            def extract(frames,focus):
                keep=frames&valid if focus else frames
                counts[g,r]=counts.get((g,r),0)+len(keep)*(3 if focus else 4)
                return [[pts if j in keep else [] for j,pts in enumerate(v)]for v in (tight if focus else raw)]
            row[str(r)]=solve(g,i,q,parse(row['previous']),r,extract)
        rows.append(row)
    print(counts)
    for r in ('8','12','20'):
        delta=[(x['g'],x['window']['contact'])for x in rows if decision(x['target'])!=decision(x[r])]
        print(r,len(delta),delta[:10])
    (P/'economy.json').write_text(json.dumps(rows,separators=(',',':')))

if __name__=='__main__':
    assert decision(None)is None
    run()
