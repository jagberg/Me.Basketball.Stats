"""Measure camera-relative movement of the visible formation before a proposed release."""
import numpy as np
import cv2 as cv
from scipy.optimize import linear_sum_assignment
import json,sys,time
from pathlib import Path
cv.setNumThreads(1)
cv.setRNGSeed(147)

def matrix(a,b,people):
    mask=np.full(a.shape,255,'u1')
    for _,_,x,y,w,h,*_ in people:
        cv.rectangle(mask,(int(x-.7*w),int(y-.6*h)),(int(x+.7*w),int(y+.6*h)),0,-1)
    points=cv.goodFeaturesToTrack(a,550,.008,12,mask=mask)
    if points is None or len(points)<24:return None
    q,ok,err=cv.calcOpticalFlowPyrLK(a,b,points,None,winSize=(25,25),maxLevel=4)
    keep=(ok[:,0]>0)&(err[:,0]<22)
    x,y=points[keep,0],q[keep,0]
    if len(x)<24:return None
    H,m=cv.findHomography(x,y,cv.RANSAC,2.4)
    if H is None or m.sum()<24 or m.mean()<.45:return None
    span=np.ptp(x[m[:,0]>0],axis=0)
    if span[0]<350 or span[1]<110:return None
    return H

def warp(points,H):
    return cv.perspectiveTransform(points.astype('f')[:,None,:],H)[:,0]

def analyze(cap,people,event):
    tick=round(5*event['t'])
    if tick<10 or not cap.set(1,tick-10):return None
    frames=[]
    for j in range(tick-10,tick+1):
        ok,img=cap.read()
        if not ok:return None
        frames.append(cv.cvtColor(img,cv.COLOR_BGR2GRAY))
    group=lambda t:people[(people[:,0]==t)&(people[:,1]>.45)&(people[:,5]>43)&(people[:,4]<people[:,5])]
    current=group(tick)
    if len(current)<5:return None
    feet=current[:,2:4].copy()
    feet[:,1]+=.5*current[:,5]
    H=np.eye(3)
    matches=np.zeros(len(feet),int)
    views=[]
    shift=[]
    for step in range(1,11):
        old=group(tick-step)
        M=matrix(frames[-1-step],frames[-step],old)
        if M is None:break
        H=H@M
        shift.append(float(np.linalg.norm(warp(np.array([[480,270]]),H)[0]-[480,270])))
        past=old[:,2:4].copy()
        past[:,1]+=.5*old[:,5]
        if len(old)<1:
            views.append(0)
            continue
        delta=np.linalg.norm(feet[:,None]-warp(past,H)[None],axis=-1)/current[:,5,None]
        stable=delta<.20
        a,b=linear_sum_assignment(np.where(stable,delta,100.))
        hit=a[stable[a,b]]
        matches[hit]+=1
        views.append(len(hit))
    if not shift:return None
    stance=event.get('stance')
    hoop=event.get('hoop')
    gap=None
    if stance and hoop:
        who=np.argmin(np.linalg.norm(current[:,2:4]-stance[:2],axis=1)/current[:,5])
        gap=float(abs(stance[0]-hoop[0])/current[who,5])
    settled=sum(v>=5 for v in views)>=5 and (matches>=6).sum()>=3
    return dict(shift=round(max(shift),1),views=views,repeated=int((matches>=6).sum()),
                gap=gap,formation=bool(settled and gap is not None and 1.<gap<3.))

def run(folder):
    start=time.monotonic()
    events=json.loads((folder/'analysis.json').read_bytes())['events']
    cap=cv.VideoCapture(str(folder/'proxy.mp4'))
    assert cap.isOpened() and cap.get(5)==5
    with np.load(folder/'proxy.lift.npz') as d:people=d['people']
    rows=[]
    for i,e in enumerate(events):
        if e.get('type') not in ('FT','FG',None) or not e.get('hoop'):continue
        obs=analyze(cap,people,e)
        rows.append(dict(index=i,t=e['t'],obs=obs))
    cap.release()
    print(folder.name,len(rows),round(time.monotonic()-start,2),flush=True)
    (Path(__file__).parent/f'formation-{folder.name}.json').write_text(json.dumps(rows))
if __name__=='__main__':
    for key in sys.argv[1:]:
        assert key in ('run163-S','run163-Q') or key.startswith('research-20261221T')
        assert Path(key).name==key
        run(Path.home()/'Movies/GloryLeague/Development/ruzzty'/key)
