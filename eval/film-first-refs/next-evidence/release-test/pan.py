"""Estimate screen motion of the distant background near each candidate."""
from pathlib import Path
import sys,json,time
import cv2,numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from escape import data
from observe import schedule

def estimate(prev,img,centre):
    mask=np.full(prev.shape,255,np.uint8)
    mask[:,max(0,centre-150):centre+150]=0
    pts=cv2.goodFeaturesToTrack(prev,300,.01,9,mask=mask)
    if pts is None or len(pts)<20:return None
    nxt,ok,err=cv2.calcOpticalFlowPyrLK(prev,img,pts,None,winSize=(17,17),maxLevel=2)
    keep=(ok.ravel()>0)&(err.ravel()<12)
    pts,nxt=pts[keep],nxt[keep]
    if len(pts)<20:return None
    M,inliers=cv2.estimateAffinePartial2D(pts,nxt,method=cv2.RANSAC,ransacReprojThreshold=1.5)
    if M is None or inliers.sum()<20 or inliers.mean()<.60:return None
    inpts=pts[inliers.ravel()!=0,0,:]
    if np.ptp(inpts[:,0])<400 or abs(np.linalg.det(M[:,:2])-1)>.08:return None
    return np.vstack([M,[0,0,1]]).tolist()

def measure():
    cv2.setNumThreads(1)
    tic=time.monotonic()
    out=[]
    cap=None
    for g,i,q,row in data():
        if i==0:
            if cap:cap.release()
            src=next(schedule(g,'wide'))[0]
            cap=cv2.VideoCapture(str(src),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
            assert [cap.get(k)for k in (3,4,5)]==[1280,720,25]
        p=row['prior']
        motion={}
        if p:
            t=p['frame']
            assert cap.set(1,t)
            prev=None
            for f in range(t,t+21):
                ok,img=cap.read()
                assert ok and cap.get(1)==f+1
                region=cv2.cvtColor(img[:145],cv2.COLOR_BGR2GRAY)
                if prev is not None:motion[f]=estimate(prev,region,q['window']['rim_x'])
                prev=region
        out.append(dict(g=g,i=i,motion=motion))
    cap.release()
    (P/'camera.json').write_text(json.dumps(out,separators=(',',':')))
    print(len(out),sum(len(r['motion'])for r in out),sum(m is None for r in out for m in r['motion'].values()),time.monotonic()-tic)
if __name__=='__main__':
    im=np.random.default_rng(1).integers(0,256,size=(145,1280),dtype=np.uint8)
    assert np.allclose(estimate(im,im,340),np.eye(3),atol=.03)
    assert estimate(im*0,im,340)is None
    measure()
