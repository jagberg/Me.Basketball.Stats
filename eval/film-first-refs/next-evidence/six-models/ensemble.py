"""Local corroboration only, using postprocessed detections, no new credit."""
from pathlib import Path
import sys,json,itertools
from math import dist
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'release-test'))
from escape import a,baseline,data,I
from blackout import test
from measured import fill

def choose(votes,wide_only=False):
    selected=[]
    for (i,u),(j,v) in itertools.combinations(votes.items(),2):
        if wide_only and 'existing'not in (i,j):continue
        if {i,j}=={'rf','existing'}:continue
        if min(u[0],v[0])>=.3 and dist(u[1:],v[1:])<=8:selected.extend((u,v))
    if not selected or any(dist(u[1:],v[1:])>12 for u,v in itertools.combinations(selected,2)):return None
    return tuple(max(selected)[1:])

def run():
    results={k:a.read(P/(k+'.json'))['rows']for k in ['rtm','damo','rf','yolox']}
    jobs=a.read(P/'jobs.json')
    rows=[]
    points={}
    for g,i,q,r in data():
        w=q['window'];k=g+str(i)
        b=baseline(q)
        v={'pair':{},'confirm':{}}
        if k in jobs:
            old=a.zipped(I/'measurements/rfplus/wide'/g/f'{i:03}.json.gz')
            assert old['meta']['start']==w['start']
            for f in jobs[k]:
                votes={}
                for name,out in results.items():
                    pts=out[k][str(f)]
                    cls='1'if name in ('rtm','damo')else '0'
                    if cls in pts:votes[name]=pts[cls]
                oldpt=max((p[:3]for p in old['rows'][f-w['start']]if p[3]==1),default=None)
                if oldpt:votes['existing']=oldpt
                for mode in v:
                    z=choose(votes,mode=='confirm')
                    if z:v[mode][f]=z
        candidates={'selected':b}
        for mode,pts in v.items():
            candidates[mode]=pts|b
            candidates[mode+'_guard']=fill(b,pts)
        points[k]=candidates
        for mode,path in candidates.items():r[mode]=test(r['prior'],path)
        rows.append(r)
    (P/'ensemble.json').write_text(json.dumps(rows,separators=(',',':')))
    (P/'points.json').write_text(json.dumps(points,separators=(',',':')))
if __name__=='__main__':
    assert not choose({'existing':[.8,0,0],'rf':[.7,1,1]})
    assert choose({'rtm':[.8,0,0],'rf':[.7,1,1]})==(0,0)
    assert not choose({'rtm':[.8,0,0],'rf':[.7,10,10]})
    run()
