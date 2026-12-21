"""Are proposed lifts supported by a nearby, directly read number?"""
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fresh import load,sensor,np,decode,classify,seed

def probe(k):
    p=Path((P/f'fresh-{k}-paired.log').read_text().splitlines()[0].split()[1])
    assert p.parent==sensor['RU']
    film=json.loads((p/'proxy.analysis.json').read_text())['video']
    with np.load(p/'proxy.lift.npz') as z:b,o=z['people'],z['objects']
    proposals=json.loads((p/'proxy.proposals.json').read_text())
    times=[q['flight'][0] for q in proposals]
    mask=np.min(abs(o[:,0,None]-times),axis=1)<=10
    rows=o[mask&(o[:,1]==3)].copy()
    rows[:,0]*=5
    rows[:,3:7]*=2
    tiles,good=sensor['views'](film,rows,'nearby',threads=6)
    x,kit=decode(tiles.reshape(-1,56,56,3))
    d=dict(x=x.reshape(len(rows),5,20,20),kit=kit[:,-1].reshape(len(rows),5).astype(bool),good=good)
    scores=[]
    for i in {'rs':[1],'rq':[0]}.get(k,[0,1]):
        votes,strict=classify(load(i),d)
        scores.append(votes*strict)
    # The shared seed routine matches whole seconds, so express each tick as a unit.
    rows[:,0]*=5
    pos=seed(b[:,:6],rows,np.minimum.reduce(scores))
    readings=[]
    for t,q in zip(times,proposals,strict=True):
        center=q['stance']
        near=(np.linalg.norm(b[:,2:4]-center[:2],axis=1)<.4*center[3])&(abs(b[:,0]-t)<=10)
        ticks,n=np.unique(b[near,0],return_counts=True)
        kept=[int(b[i,0]-t) for i in pos if near[i] and b[i,0] in ticks[n==1]]
        readings.append(dict(t=q['t'],ticks=kept))
    assert len(readings)==len(proposals)
    (P/f'nearby-{k}.json').write_text(json.dumps(readings))
    print(k,len(readings),[r for r in readings if r['ticks']],flush=True)

if __name__=='__main__':
    for k in ['j9','rq','rs','j2']:probe(k)
