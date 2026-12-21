"""Can independent small-hoop observations agree across a camera pan?"""
from pathlib import Path
from itertools import combinations
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from formation import matrix,warp,analyze
from residual import read,test
from july_path import HOME,track,detector_session,np,cv,follow,route,decision,net_signal,net_change

def similar(a,b):
    h=min(a['stance'][3],b['stance'][3])
    return (3<b['t']-a['t']<25 and
            np.linalg.norm(np.subtract(a['stance'][:2],b['stance'][:2]))<.5*h and
            np.linalg.norm(np.subtract(a['ball'],b['ball']))<.5*h and
            (a['end'][0]-a['ball'][0])*(b['end'][0]-b['ball'][0])>0 and
            all(q['present']>=7 and q['end'][1]<q['ball'][1]-.35*h for q in [a,b]))

def locate(proxy,b,o,q):
    f=q['flight'][0]+5
    if f<8 or not proxy.set(1,f-8):return
    images={}
    for k in range(f-8,f+9):
        ok,frame=proxy.read()
        if not ok:return
        images[k]=cv.cvtColor(frame,cv.COLOR_BGR2GRAY)
    transforms={f:np.eye(3)}
    for step in [1,-1]:
        for i in range(1,9):
            k=f+step*i
            H=matrix(images[k],images[k-step],b[b[:,0]==k])
            if H is None:break
            transforms[k]=transforms[k-step]@H
    hits=[]
    for k,H in transforms.items():
        for r in o[(o[:,0]==k)&(o[:,1]==10)&(o[:,2]>=.15)&(o[:,5]>10)&(o[:,5]<42)]:
            xy=warp(np.array([r[3:5]]),H)[0]
            if np.linalg.norm(xy-q['end'])<1.8*q['stance'][3]:hits.append([k,*xy,r[5]])
    if not hits:return
    hits=np.asarray(hits)
    groups=[]
    for h in hits:
        group=hits[np.linalg.norm(hits[:,1:3]-h[1:3],axis=1)<.6*h[3]]
        if len(np.unique(group[:,0]))>=3:groups.append(np.median(group,axis=0))
    if not groups:return
    _,x,y,w=np.median(groups,axis=0)
    if np.max(np.linalg.norm(np.array(groups)[:,1:3]-[x,y],axis=1))>w*.6:return
    return dict(t=f/5,hoop=[float(x),float(y)],width=float(w))

def run(k,net):
    folder=Path((P/f'fresh-{k}-paired.log').read_text().splitlines()[0].split()[1])
    assert folder.parent==HOME
    with np.load(folder/'proxy.lift.npz') as z:b,o=z['people'],z['objects']
    pairs=[(a,c) for a,c in combinations(sorted(read(folder/'proxy.proposals.json'),key=lambda r:r['t']),2) if similar(a,c)]
    print(k,'pairs',[(a['t'],c['t']) for a,c in pairs])
    if not pairs:return []
    cap=cv.VideoCapture(read(folder/'analysis.json')['video'])
    proxy=cv.VideoCapture(str(folder/'proxy.mp4'))
    assert cap.get(5)==25 and proxy.get(5)==5
    result=[]
    try:
        for t,q in sorted({q['t']:q for pair in pairs for q in pair}.items()):
            e=locate(proxy,b,o,q)
            if not e:
                print(k,t,'unregistered')
                continue
            obs=analyze(proxy,b,dict(q,hoop=e['hoop']))
            frames=track(net,cap,e)
            path=route(frames,.30)
            # Supply the agreed basket as the precise anchor for the existing strip tracker.
            points,strip=follow(cap,e,np.array([[e['t'],10,1,*e['hoop'],e['width'],1]]),after=40)
            images=np.stack([strip[j] for j in sorted(strip)]) if strip else []
            base=decision(dict(positions=points,through_net=net_signal(points,net_change(points,strip))),images)
            row=dict(t=t,anchor=e,formation=obs and obs['formation'],path=path,
                     residual=test(strip,path) if path else None,base=base)
            print(k,row,flush=True)
            result.append(dict(row,frames=frames))
    finally:cap.release();proxy.release()
    return result

if __name__=='__main__':
    a=dict(t=1,stance=[100,200,30,80],ball=[120,150],end=[170,90],present=8)
    assert similar(a,dict(a,t=10)) and not similar(a,dict(a,t=2))
    net=detector_session(True)
    for k in ['j2','j9','rq','rs']:
        (P/f'pan-{k}.json').write_text(json.dumps(run(k,net)))
