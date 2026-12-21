"""Check every July unresolved candidate after direction replay."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from crop_path import track,detector_session,cv,np,HOME
from crop_score import route
from prior import follow,net_change,net_signal,mesh,decision
from net_pulse import make

def measure(net,k):
    folder=Path((P/f'fresh-{k}-paired.log').read_text().splitlines()[0].split()[1])
    assert folder.parent==HOME
    report=json.loads((folder/'analysis.json').read_text())
    events=report['events'] or json.loads((P/f'side-{folder.name}.json').read_text())['calls']
    cap=cv.VideoCapture(report['video'])
    with np.load(folder/'proxy.lift.npz') as z:obj=z['objects']
    obj[:,0]/=5
    output=[]
    for e in events:
        rims=obj[(obj[:,1]==10)&(obj[:,2]>.15)&(np.abs(obj[:,0]-e['rim'])<1)&
                 (np.linalg.norm(obj[:,3:5]-e['hoop'],axis=1)<20)&(obj[:,5]>14)&(obj[:,5]<42)]
        if not len(rims):
            print(k,e['t'],'missing rim',flush=True)
            continue
        anchor=dict(t=e['rim'],hoop=e['hoop'],width=float(np.median(rims[:,5])))
        frames=track(net,cap,anchor)
        pts,strip=follow(cap,anchor,obj,after=35)
        pulse=net_change(pts,strip)
        region=np.stack([strip[j] for j in sorted(strip)]) if strip else []
        m=mesh(region)
        resolution=decision(dict(positions=pts,through_net=net_signal(pts,pulse)),region)
        row=dict(t=e['t'],rim=e['rim'],flight=route(frames,.30),support=make(pts,pulse,m),
                 base=resolution,frames=frames,mesh=m,points=pts,pulse=pulse)
        output.append(row)
        print(k,e['t'],len(frames),sum(bool(d) for _,d in frames),row['flight'],row['support'],resolution,flush=True)
    cap.release()
    (P/f'july-{k}.json').write_text(json.dumps(output))
if __name__=='__main__':
    net=detector_session(False)
    for k in ('j2','j9'):measure(net,k)
