"""Inspect unassigned first flights at a repeatedly observed basket."""
import sys,json
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path[:0]=[str(P),str(P.parents[3])]
from repeat_ft import evidence,np,cv
from ruzzty_net import follow,net_change,net_signal
from ruzzty_mesh import decision,evidence as mesh

def earlier(folder,events):
    pairs=evidence(folder,events)
    if not pairs:return []
    with np.load(folder/'proxy.lift.npz') as z:obj=z['objects']
    obj[:,0]/=5
    film=json.loads((folder/'proxy.analysis.json').read_text())['video']
    cap=cv.VideoCapture(film)
    found=[]
    try:
        for pair in pairs:
            t=pair['first']
            if any(abs(e['t']-t)<.85 and e.get('made') is not None for e in events):continue
            hoop=events[pair['index']]['hoop']
            rims=obj[(obj[:,1]==10)&(obj[:,2]>.15)&(obj[:,0]>=t)&(obj[:,0]<t+1.65)&
                     (np.linalg.norm(obj[:,3:5]-hoop,axis=1)<20)&(obj[:,5]>14)&(obj[:,5]<42)]
            if len(np.unique(rims[:,0]))<3:continue
            anchor=np.median(rims[:,3:6],axis=0)
            if np.percentile(np.linalg.norm(rims[:,3:5]-anchor[:2],axis=1),75)>anchor[2]*.5:continue
            event=dict(t=t+1,hoop=anchor[:2].tolist(),width=float(anchor[2]))
            points,strip=follow(cap,event,obj,after=35)
            if not strip:continue
            changes=net_change(points,strip)
            net=dict(positions=points,through_net=net_signal(points,changes))
            frames=np.stack([strip[j] for j in sorted(strip)])
            outcome,reason=decision(net,frames)
            found.append(dict(release=t,rim=event,net=net,pulse=changes,mesh=mesh(frames),outcome=outcome,reason=reason))
    finally:cap.release()
    return found

if __name__=='__main__':
    for key in sys.argv[1:]:
        assert key in ('run163-S','run163-Q') or key.startswith('research-20261221T')
        assert Path(key).name==key
        folder=Path.home()/'Movies/GloryLeague/Development/ruzzty'/key
        events=json.loads((folder/'analysis.json').read_text())['events']
        results=earlier(folder,events)
        print(key,results)
