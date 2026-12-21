"""Measure rim evidence for each existing lift regardless of rim nomination."""
from pathlib import Path
import json,sys,time
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from july_path import HOME,track,detector_session,np,cv,follow,net_change,net_signal,mesh,decision,route,make

def anchor(q,objects):
    t=q['t']+1
    hoops=objects[(objects[:,1]==10)&(objects[:,2]>.15)&(objects[:,5]>=14)&(objects[:,5]<=42)&
                  (abs(objects[:,0]-t)<=.65)]
    for r in sorted(hoops,key=lambda r:np.linalg.norm(r[3:5]-q['end'])+100*abs(r[0]-t)):
        if np.linalg.norm(r[3:5]-q['end'])>max(150,2*q['stance'][3]):continue
        near=hoops[np.linalg.norm(hoops[:,3:5]-r[3:5],axis=1)<1.5*r[5]]
        if len(np.unique(near[:,0]))<3 or abs(t-r[0])>.21:continue
        return dict(t=float(r[0]),hoop=r[3:5].tolist(),width=float(np.median(near[:,5])))

def run(net,k):
    log=(P/f'fresh-{k}-paired.log').read_text()
    folder=Path(log.splitlines()[0].split()[1])
    assert 'Verified exports' in log and folder.parent==HOME
    with np.load(folder/'proxy.lift.npz') as z:obj=z['objects']
    obj[:,0]/=5
    cap=cv.VideoCapture(json.loads((folder/'proxy.analysis.json').read_bytes())['video'])
    assert (cap.get(3),cap.get(4),cap.get(5))==(1920,1080,25)
    output=[]
    try:
        for q in json.loads((folder/'proxy.proposals.json').read_bytes()):
            e=anchor(q,obj)
            result=dict(t=q['t'],anchor=e)
            output.append(result)
            if not e:continue
            frames=track(net,cap,e)
            pts,strip=follow(cap,e,obj,after=35)
            pulse=net_change(pts,strip)
            region=np.stack([strip[j] for j in sorted(strip)]) if strip else []
            base=decision(dict(positions=pts,through_net=net_signal(pts,pulse)),region)
            result.update(frames=frames,cross=route(frames,.30),support=make(pts,pulse,mesh(region)),base=base)
            print(k,q['t'],len(frames),result['cross'],result['support'],base,flush=True)
    finally:cap.release()
    (P/f'from-lift-{k}.json').write_text(json.dumps(output))
if __name__=='__main__':
    obj=np.array([[1+j/5,10,.9,200,90,20] for j in (-1,0,1)])
    q={'t':0,'end':[180,100],'stance':[0,0,0,70]}
    assert anchor(q,obj)['t']==1 and not anchor(q,obj[:2])
    start=time.monotonic()
    net=detector_session(True)
    for k in ['rq','rs','j2','j9']:run(net,k)
    print('seconds',time.monotonic()-start)
