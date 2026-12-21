"""Offline trial to recover the first release of a free-throw sequence."""
import sys,json
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from prior import earlier,cv,np
from net_pulse import make
from crop_path import track,detector_session
from crop_score import route
from formation import analyze
from repeat_ft import flight

def close(links,shot):
    return [r for r in links if -4.5<=r['t']-shot['t']<=.55 and r['strength']>.70 and
            np.linalg.norm(np.subtract(r['box'][:2],shot['stance'][:2]))<.38*r['box'][3]]

def propose(folder,calls,net):
    proposals=json.loads((folder/'proxy.proposals.json').read_text())
    linked=json.loads((folder/'proxy.linked.json').read_text())
    candidates=[]
    for row in earlier(folder,calls):
        if row['outcome'] is False or not make(row['net']['positions'],row['pulse'],row['mesh']):continue
        q=next(r for r in proposals if r['t']==row['release'])
        if len(close(linked,q))<4:continue
        if not any(3<e['t']-q['t']<25 and e['type']=='FT' and close(linked,e)
                   and np.linalg.norm(np.subtract(e['hoop'],row['rim']['hoop']))<20 for e in calls):continue
        candidates.append((q,row['rim'],None))
    with np.load(folder/'proxy.lift.npz') as z:people,obj=z['people'],z['objects']
    proxy=cv.VideoCapture(str(folder/'proxy.mp4'))
    try:
        for ix,e in enumerate(calls):
            if e['source']!='lift_passage' or e.get('made') is not None:continue
            later=[r for r in calls if 3<r['t']-e['t']<25 and r.get('hoop') and r.get('stance')
                   and np.linalg.norm(np.subtract(r['hoop'],e['hoop']))<20 and r.get('type') in (None,'FT')]
            q=[p for p in proposals if abs(p['t']-e['t'])<.4 and flight(p,e['hoop'])]
            if len(q)!=1 or len(later)!=1:continue
            q=q[0]
            other=later[0]
            if np.linalg.norm(np.subtract(e['stance'][:2],other['stance'][:2]))>.42*q['stance'][3]:continue
            if len(close(linked,e))<4 or len(close(linked,other))<4:continue
            views=[analyze(proxy,people,r) for r in (e,other)]
            if not all(v and v['formation'] for v in views):continue
            rims=obj[(obj[:,1]==10)&(obj[:,2]>.15)&(np.abs(obj[:,0]/5-e['rim'])<1)&
                     (np.linalg.norm(obj[:,3:5]-e['hoop'],axis=1)<20)&(obj[:,5]>14)&(obj[:,5]<42)]
            if len(np.unique(rims[:,0]))<3:continue
            candidates.append((q,dict(t=e['rim'],hoop=e['hoop'],width=float(np.median(rims[:,5]))),ix))
    finally:proxy.release()
    video=json.loads((folder/'proxy.analysis.json').read_text())['video']
    cap=cv.VideoCapture(video)
    changes=[]
    try:
        for q,rim,ix in candidates:
            if any(j!=ix and (abs(e['t']-q['t'])<.85 or (e.get('rim') is not None and abs(e['rim']-rim['t'])<.5)) for j,e in enumerate(calls)):continue
            frames=route(track(net,cap,rim),.30)
            if not frames:continue
            if ix is None:
                event=dict(t=q['t'],rim=rim['t'],stance=q['stance'][:2],hoop=rim['hoop'],credit=None)
                calls.append(event)
            else:event=calls[ix]
            event.update(type='FT',made=True,status='Probable',source='paired_visual_passage')
            changes.append(dict(t=q['t'],frames=frames,added=ix is None))
    finally:cap.release()
    calls.sort(key=lambda r:r['t'])
    return changes

def install(fusion):
    previous=fusion.process
    def process(base):
        calls,trace=previous(base)
        changes=propose(base.parent,calls,detector_session(True))
        (base.parent/'pair-recovery.json').write_text(json.dumps(changes))
        if changes:
            data=json.loads(base.with_suffix('.analysis.json').read_text())
            linked=json.loads(base.with_suffix('.linked.json').read_text())
            fusion.render(base.parent,Path(data['video']),calls,linked,stem='fusion')
        print('Visual pair recovery',changes,flush=True)
        return calls,trace
    fusion.process=process

if __name__=='__main__':
    from net_pulse import HOME
    net=detector_session(False)
    for key in sys.argv[1:]:
        assert key in ('run163-S','run163-Q') or key.startswith('research-20261221T')
        assert Path(key).name==key
        folder=HOME/key
        events=json.loads((folder/'proxy.fusion.json').read_text())['events']
        before=[e.copy() for e in events if e['made'] is not None]
        changes=propose(folder,events,net)
        assert all(e in events for e in before)
        print(key,changes,flush=True)
