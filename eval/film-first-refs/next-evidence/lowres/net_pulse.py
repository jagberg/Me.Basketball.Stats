"""Time-ordered rim passage and persistent net change. No event or label inputs."""
import json,sys,time
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[3]))
from ruzzty_net import follow,net_change,net_signal
from ruzzty_mesh import decision,evidence as mesh
import cv2 as cv
import numpy as np
HOME=Path.home()/'Movies/GloryLeague/Development/ruzzty'

def make(points,pulse,m):
    if not m or not m['clean'] or m['stable']<.8 or m['same']>.72:return False
    if not pulse or sum(v>=5 for v in pulse[:6])<4:return False
    for f,x,y in points:
        if abs(x)>.30 or abs(y)>.18:continue
        if not any(f-5<=i<f and abs(u)<.5 and v<-.35 for i,u,v in points):continue
        if not any(f<i<=f+4 and abs(u)<.35 and .2<v<.75 for i,u,v in points):continue
        if any(f+4<=i<=f+12 and abs(u)<.75 and .75<v<1.65 for i,u,v in points):
            return True
    return False

def inspect(folder,key):
    out=P/f'net-{key}.json'
    if out.exists():return
    start=time.monotonic()
    old=HOME/f'run163-{key[-1]}'
    proposals=json.loads((old/'proxy.rim.json').read_bytes())
    with np.load(old/'proxy.npz') as z:objects=z['objects']
    film=json.loads((folder/'proxy.analysis.json').read_bytes())['video']
    cap=cv.VideoCapture(film,cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,3])
    assert cap.isOpened() and cap.get(3)==1920 and cap.get(5)==25
    output=[]
    for n,e in enumerate(proposals):
        points,region=follow(cap,e,objects,after=35)
        changes=net_change(points,region)
        net=dict(positions=points,through_net=net_signal(points,changes))
        frames=np.stack([region[j] for j in sorted(region)]) if region else []
        outcome,source=decision(net,frames)
        support=make(points,changes,mesh(frames))
        output.append(dict(t=e['t'],base=outcome,source=source,support=support))
        if n%40==0:print(key,n,len(output),round(time.monotonic()-start,1),flush=True)
    cap.release()
    out.write_text(json.dumps(output,indent=2))
    print(key,len(output),round(time.monotonic()-start,1),flush=True)

if __name__=='__main__':
    pts=[(1,0,-.5),(4,0,0),(6,0,.3),(10,.1,1)]
    ok=dict(clean=True,stable=.95,same=.55)
    assert make(pts,[6]*6,ok) and not make(pts[1:],[6]*6,ok)
    assert not make(pts,[6]*3,ok) and not make(pts,[6]*6,dict(ok,same=.99))
    for k in ('S','Q'):
        film=HOME/f'run163-{k}'
        inspect(film,'native'+k)
        log=P/f'fresh-r{k.lower()}-2.log'
        reduced=Path(log.read_text().splitlines()[0].split()[1])
        assert reduced.parent==HOME
        inspect(reduced,'low'+k)
