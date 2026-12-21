"""Falsification using symmetric local time and space translations."""
from pathlib import Path
from collections import Counter
from math import dist
import json,sys,gzip
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from venue_score import inputs,ball_series,choose,agree,bodies,build
from functools import lru_cache

def same(a,b,dt):
    if not a or not b or abs(a['frame']+dt-b['frame'])>4:return False
    errors=[dist(p[:2],b['body'][f+dt][:2])for f,p in a['body'].items()if f+dt in b['body']]
    return len(errors)>=2 and sum(errors)/len(errors)<=12

def trial(obs,paths):
    paths={k:v for k,v in paths.items()if not k.endswith('down')}
    seq={'all':build(obs),'even':build(obs[::2]),'odd':build(obs[1::2])}
    @lru_cache(None)
    def candidate(key,view,x,t):
        return choose(seq[view],paths[key],x,t)[1]
    offsets=[(0,0),(0,-8),(0,8),(-60,0),(60,0)]
    verdicts=[]
    for x,t in offsets:
        originals=[candidate(k,'all',x,t)for k in paths]
        a=originals[0]
        if not a or any(not agree(a,b)for b in originals[1:]):
            verdicts.append(0)
            continue
        if not all(any(agree(candidate(k,'all',x,t),candidate(k,view,x,t)) for view in ('even','odd')) for k in paths):
            verdicts.append(1)
            continue
        alias=any(same(candidate(k,'all',x,t),candidate(k,'all',x+dx,t+dt),dt)for dx,dt in offsets[1:] for k in paths)
        verdicts.append(2 if alias else 3)
    return verdicts

def run(g):
    records=[]
    for i,((_,_,start,stop,_,_),paths) in enumerate(zip(inputs(g),ball_series(g),strict=True)):
        with gzip.open(P/'observations/venue'/g/f'{i:03}.json.gz')as fp:d=json.load(fp)
        assert d['meta']['start']==start and d['meta']['stop']==stop
        obs=[(start+j,bodies(v))for j,v in enumerate(d['rows'])]
        records.append(trial(obs,paths))
    (P/f'{g}-aliases.json').write_text(json.dumps(records))
    for minimum in [1,2,3]:
        print(g,minimum,[sum(k>=minimum for k in col) for col in zip(*records)])
if __name__=='__main__':
    a={'frame':20,'body':{20:[4,8],21:[6,10]}}
    assert same(a,{'frame':28,'body':{28:[4,9],29:[7,10]}},8)
    assert not same(a,a,8)
    for g in sys.argv[1]:run(g)
