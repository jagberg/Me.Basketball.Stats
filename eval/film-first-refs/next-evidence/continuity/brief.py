"""Compare brief hand approaches and changes of ball velocity on direct measurements."""
from pathlib import Path
from math import dist,hypot
import json,gzip,sys
from collections import Counter
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from venue_score import inputs,ball_series,contacts,bodies,build

def velocity(ball,a,b):
    return tuple(25*(y-x)/(b-a) for x,y in zip(ball[a],ball[b]))

def short(seq,ball):
    events=[]
    for k,tr in enumerate(seq):
        clusters=[]
        for f,_,_ in contacts(tr,ball):
            if not clusters or f-clusters[-1][-1]>2:clusters.append([])
            clusters[-1].append(f)
        for cluster in clusters:
            if not 2<=len(cluster)<=3 or cluster[-1]-cluster[0]>2:continue
            a,b=cluster[0],cluster[-1]
            if not all(f in ball for f in range(a-3,b+4)):continue
            pre=velocity(ball,a-3,a)
            post=velocity(ball,b,b+3)
            speed=hypot(*post)
            if speed<=140:continue
            events.append(dict(track=k,start=a,stop=b,speed=round(speed,1),
                               change=round(dist(pre,post),1),before=round(hypot(*pre),1)))
    return events

def run(g):
    details=[]
    for i,((_,_,start,stop,*_),paths) in enumerate(zip(inputs(g),ball_series(g),strict=True)):
        with gzip.open(P/'observations/venue'/g/f'{i:03}.json.gz') as fp:d=json.load(fp)
        assert d['meta']['start']==start and d['meta']['stop']==stop
        seq=build([(start+j,bodies(obs))for j,obs in enumerate(d['rows'])])
        out={}
        for key,dx,dt in [('real',0,0),('left',-60,0),('right',60,0),('early',0,-8),('late',0,8)]:
            out[key]={k:short(seq,{f+dt:(x+dx,y)for f,(x,y) in p.items()}) for k,p in paths.items() if not k.endswith('down')}
        details.append(dict(start=start,signals=out))
    (P/f'{g}-brief.json').write_text(json.dumps(details))
    for key in details[0]['signals']:
        pairs=[x['signals'][key] for x in details]
        support=sum(any(a['track']==b['track']and abs(a['start']-b['start'])<=1 for a in p.get('0',[])for b in p.get('140',[]))for p in pairs)
        print(g,key,{k:sum(bool(p[k])for p in pairs)for k in pairs[0]},support)

if __name__=='__main__':
    assert velocity({1:(3,4),4:(6,7)},1,4)==(25,25)
    assert not short([], {})
    for g in sys.argv[1]:run(g)
