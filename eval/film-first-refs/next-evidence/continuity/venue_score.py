"""Anonymous support under cross-venue transfer. No per-player labels."""
from pathlib import Path
from collections import Counter
from statistics import median
import sys,json,gzip,time
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from venue import inputs
from pose_lineage import bodies,build
from carry import contacts,select
from pose_lineage import agree

def ball_series(g):
    if g in 'WA':
        cache={str(o)+suffix:json.loads((P/f'{g}{o}-{file}.json').read_text()) for suffix,file in (('','paths'),('down','late')) for o in (0,140)}
        for group in zip(*cache.values(),strict=True):
            a,b=group[:2]
            assert all(round(25*q['t'])==round(25*a['t'])for q in group)
            assert a['index']==b['index'] and a['t']==b['t']
            yield {name:{t:(x,y) for t,x,y in r['path']} for name,r in zip(cache,group,strict=True)}
    else:
        for r in json.loads((P.parent/f'{g}-fast.json').read_text()):
            yield {'fast':{j+r['start']:tuple(obs[0][1:]) for j,obs in enumerate(r['chosen'])if obs}}

def choose(seq,ball,dx=0,dt=0):
    shifted={f+dt:(x+dx,y)for f,(x,y) in ball.items()}
    trials=[contacts(tr,shifted) for tr in seq]
    return select(seq,trials,False),select(seq,trials,True)

def compare(rows,ball):
    opts={}
    for mode,dx,dt in [('real',0,0),('left',-60,0),('right',60,0),('late',0,8),('early',0,-8)]:
        close,carry=choose(rows['all'],ball,dx,dt)
        opts[mode+'_close']=close
        opts[mode]=carry
        # Every other frame makes the five-frame timing gate harder to satisfy.
        even,odd=[choose(rows[k],ball,dx,dt)[1] for k in ('even','odd')]
        opts[mode+'_either']=carry if agree(carry,even) or agree(carry,odd) else None
        opts[mode+'_both']=carry if agree(carry,even) and agree(carry,odd) else None
    return opts

def run(g,limit=None):
    tic=time.monotonic()
    records=[]
    for i,((src,sched,start,stop,left,top),paths)in enumerate(zip(inputs(g),ball_series(g),strict=True)):
        if limit and i>=limit:break
        path=P/'observations/venue'/g/f'{i:03}.json.gz'
        with gzip.open(path)as fp:data=json.load(fp)
        m=data['meta']
        assert [m[k]for k in ('i','start','stop','left','top')]==[i,start,stop,left,top]
        assert all(start<=t<stop for ball in paths.values()for t in ball)
        assert len(data['rows'])==stop-start
        obs=[(start+j,bodies(raw))for j,raw in enumerate(data['rows'])]
        seq=dict(all=build(obs),even=build(obs[::2]),odd=build(obs[1::2]))
        rec=dict(i=i,start=start,stop=stop,seconds=data['seconds'],variants={})
        for key,ball in paths.items():
            rec['variants'][key]=compare(seq,ball)
        records.append(rec)
    print(g,len(records),round(time.monotonic()-tic,1),round(sum(r['seconds']for r in records),1))
    for k in records[0]['variants']:
        counts=Counter(v for r in records for v,p in r['variants'][k].items() if p)
        print(k,dict(counts))
    if g in 'WA':
        for method in ['real','real_close','real_either','real_both']:
            pairs=[(r['variants']['0'][method],r['variants']['140'][method]) for r in records]
            print(g,method,'both issued',sum(bool(a and b)for a,b in pairs),'agree',sum(agree(a,b)for a,b in pairs))
    if not limit:(P/(g+'-contacts.json')).write_text(json.dumps(records,separators=(',',':')))

if __name__=='__main__':
    for g in sys.argv[1]:run(g)
