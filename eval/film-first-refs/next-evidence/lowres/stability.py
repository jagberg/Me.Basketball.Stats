"""Repeat the existing pair attribution with frame shifts. No evaluation inputs."""
import sys,json
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import pair_recovery as pair
from net_pulse import HOME
from crop_score import route
from rim_vote import votes,fallback,fusion

def folder(k):
    d=Path((P/f'fresh-{k}-paired.log').read_text().splitlines()[0].split()[1])
    assert d.parent==HOME
    return d

def anchors(k):
    d=folder(k)
    saved=[]
    orig=pair.track
    def collect(net,cap,rim):
        saved.append(rim)
        return []
    pair.track=collect
    try:
        events=json.loads((d/'proxy.fusion.json').read_bytes())['events']
        assert not pair.propose(d,events,None)
    finally:pair.track=orig
    assert len(saved)==1
    return saved[0]

def trial(k,net,e):
    d=folder(k)
    cap=pair.cv.VideoCapture(json.loads((d/'analysis.json').read_bytes())['video'])
    paths=[]
    try:
        for dt in range(-2,3):
            frames=pair.track(net,cap,dict(e,t=e['t']+dt/25))
            path=route(frames,.30)
            paths.append(path)
            print(k,dt,len(frames),path,flush=True)
    finally:cap.release()
    return paths

def direction():
    d=folder('rs')
    rows=votes(d/'proxy.mp4')
    with pair.np.load(d/'proxy.lift.npz') as z:
        iv=fusion.changeover(z['people'],float(z['line']),json.loads((d/'proxy.analysis.json').read_bytes())['duration'])
    resolved=json.loads((d/'experiment.analysis.json').read_bytes())['events']
    linked=json.loads((d/'proxy.linked.json').read_bytes())
    def count(obs):return sum(bool(fallback(t,resolved,iv,obs)) for t in obs)
    print('support',rows,iv,'total',count(rows))
    print('removals',[(t,count({s:v for s,v in rows.items() if s!=t})) for t in rows])
    for strength in [.7,.75,.8,.85,.9]:
        reduced={s:v for s,v in rows.items() if any(abs(r['t']-s)<1 and r['strength']>=strength for r in linked)}
        print('strength',strength,count(reduced))
    assert count(rows)>0 and not count({})

if __name__=='__main__':
    direction()
    selected={k:anchors(k) for k in ('rq','j9')}
    results={}
    for enabled in [False,True]:
        net=pair.detector_session(enabled)
        print('session',enabled,net.get_providers(),flush=True)
        results[str(enabled)]={k:trial(k,net,e) for k,e in selected.items()}
    for k in selected:
        print('agreement',k,sum(a==b for a,b in zip(results['False'][k],results['True'][k],strict=True)))
    (P/'stability.json').write_text(json.dumps(results))
