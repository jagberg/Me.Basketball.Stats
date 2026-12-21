"""Retain jumps that the camera can explain."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from endpoint import drop
from formation import cv,np,matrix,warp

def measure(cap,people,a,b):
    start=int(a['t']*5)
    assert b['t']==a['t']+1
    if not cap.set(1,start):return None
    H=np.eye(3)
    for index in range(start,start+6):
        ok,img=cap.read()
        if not ok:return None
        gray=cv.cvtColor(img,cv.COLOR_BGR2GRAY)
        if index>start:
            mask=people[(people[:,0]==index-1)&(people[:,1]>.45)]
            step=matrix(last,gray,mask)
            if step is None:return None
            H=step@H
        last=gray
    x,y=a['box'][:2]
    u,v=warp(np.array([[x,y]]),H)[0]
    if not np.isfinite([u,v]).all():return None
    return float(b['box'][0]-u)

def inspect(folder):
    rows=json.loads((folder/'proxy.linked.json').read_bytes())
    proposals=json.loads((folder/'proxy.proposals.json').read_bytes())
    candidates=drop(rows)
    if not candidates:return []
    with np.load(folder/'proxy.lift.npz') as z:people=z['people']
    cap=cv.VideoCapture(str(folder/'proxy.mp4'))
    assert cap.isOpened() and cap.get(5)==5
    result=[]
    try:
        for t in candidates:
            a,b=[r for r in rows if abs(t-r['t'])<=1]
            corrected=measure(cap,people,a,b)
            result.append(dict(t=t,dx=round(b['box'][0]-a['box'][0]),residual=corrected,
                               omit=corrected is not None and abs(corrected)>240,
                               proposals=[q['t'] for q in proposals if abs(t-q['t'])<=2]))
    finally:cap.release()
    return result

if __name__=='__main__':
    home=Path.home()/'Movies/GloryLeague/Development/ruzzty'
    for k in ['S','Q','rs-repeat','rq-recover','j2-paired','j9-recover']:
        d=home/f'run163-{k}' if len(k)==1 else Path((P/f'fresh-{k}.log').read_text().splitlines()[0].split()[1])
        assert d.parent==home
        print(k,inspect(d))
