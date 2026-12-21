"""Determine attack direction from relative team positions, independent of target identity."""
import sys,json
from pathlib import Path
from collections import defaultdict
import numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[3]))
import ruzzty_identity as ri

def vote(t,people,objects,kit,line,method='dark'):
    basket=objects[(objects[:,1]==10)&(objects[:,2]>.3)&(objects[:,5]>14)&(objects[:,5]<42)]
    sides=set(np.sign(basket[:,3]-480))
    if len(sides)!=1 or np.median(abs(basket[:,3]-480))<90:return 0
    _,confidence,x,y,w,h=people.T
    light,jersey,pads,shoes,pink,red=kit.T
    on=(confidence>.6)&(y+h/2>line+8)&(h>45)&(w<.8*h)&(y+h/2<532)
    team=on&(light>.47)&(red<.055)
    other=on&(light<.17)
    if method=='red':
        other=on&(red>.25)
    if method=='blue':
        team=on&(jersey>.10)&(red<.055)&(light>.37)
        other=on&(jersey<.045)&(light>.27)&(red<.055)
    if not (3<=team.sum()<=5 and 3<=other.sum()<=5):return 0
    dx=np.median(x[other])-np.median(x[team])
    if abs(dx)<.25*np.median(h[team|other]):return 0
    return int(np.sign(dx))

def decide(samples,duration):
    blocks=defaultdict(list)
    for t,v in samples:
        side=1 if t<.43*duration else -1 if t>.57*duration else 0
        if side and v:blocks[side,int(t//15)].append(v)
    votes={1:[],-1:[]}
    for (side,_),v in blocks.items():
        if abs(sum(v))>=2:votes[side].append(int(np.sign(sum(v))))
    result=[]
    for side,v in votes.items():
        if len(v)<10 or abs(sum(v))<.30*len(v):continue
        result.append(int(np.sign(sum(v)))*side)
    return dict(counts=[[v.count(-1),v.count(1)] for v in votes.values()],
                first=result[0] if len(result)==2 and result[0]==result[1] else None)

def measure(folder):
    with np.load(folder/'proxy.npz') as d:
        assert d['complete']
        b,o,c=d['people'],d['objects'],d['crops']
    line=json.loads((folder/'proxy.identity.json').read_text())['far_sideline_y']
    if line is None:return None
    colors=np.vstack([ri.measure(x) for x in np.array_split(c,100)])
    samples={k:[] for k in ('dark','red','blue')}
    for t in np.unique(b[:,0]):
        start,end=np.searchsorted(b[:,0],[t,t+1])
        a,z=np.searchsorted(o[:,0],[t,t+1])
        for name,v in samples.items():
            v.append((t,vote(t,b[start:end],o[a:z],colors[start:end],line,name)))
    return {k:decide(v,int(b[:,0].max())+1) for k,v in samples.items()}

if __name__=='__main__':
    assert decide([],1000)['first'] is None
    samples=[(t,1 if t<500 else -1) for t in range(1000)]
    assert decide(samples,1000)['first']==1
    assert decide([(t,1) for t,_ in samples],1000)['first'] is None
    for name in sys.argv[1:]:
        assert name in ('run163-S','run163-Q') or name.startswith('research-20261221T')
        assert Path(name).name==name
        folder=Path.home()/'Movies/GloryLeague/Development/ruzzty'/name
        print(name,measure(folder),flush=True)
