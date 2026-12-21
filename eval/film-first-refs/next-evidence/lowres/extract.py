"""Extract at frozen detector coordinates without any film review inputs."""
from collections import deque
from pathlib import Path
import sys,time
import cv2 as cv
import numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[1]/'read-42'))
from reader import sample,RU,STORE
from pins import TILES
import hashlib
cv.setNumThreads(1)
games={
 'rs':('film-720-control/720p.mp4','research-20261219T015127Z-ae7087c712'),
 'rq':('film-720-control/720p-Q.mp4','research-20261219T015127Z-04978b33b8'),
 's':('film/2026-10-08 Ruzzty Old Boys v Spars.mp4',0),
 'q':('film/2026-10-22 Ruzzty Old Boys v QBC Dolphins.mp4',1),
 'sl':('film-720-control/720p.mp4',0),
 'ql':('film-720-control/720p-Q.mp4',1),
 'j2':('film/2026-07-02 Ruzzty Old Boys v Runamuk.mp4','research-20261219T021904Z-b6e93b895f'),
 'j9':('film/2026-07-09 Ruzzty Old Boys v QBC Team Wolves.mp4','research-20261219T021904Z-35d5370c5b'),
 'a':('absence-1080/all-player-pilot/aces05/input.mp4','absence-1080/all-player-pilot/aces05'),
 'w':('absence-1080/native/2026-11-19 Ruzzty Old Boys v whatever.mp4','research-20261219T203657Z-62e96f5beb')}
def digest(file):
    with file.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(key):
    start=time.monotonic()
    dest=P/(key+'.npz')
    if dest.exists():
        print('reuse',key,digest(dest),flush=True)
        return
    film,ref=games[key]
    if isinstance(ref,int):
        path=STORE/f'{ref}.npz'
        assert digest(path)==TILES[ref]
        with np.load(path) as data: rows=data['fields']
    else:
        path=RU/ref/'proxy.npz'
        with np.load(path) as data: obs=data['objects']
        rows=obs[obs[:,1]==3].copy()
        rows[:,0]=np.rint(rows[:,0]*25)
        rows[:,3:7]*=2
    tiles,good=views(RU/film,rows,key)
    with dest.with_suffix('.part').open('wb') as out:
        np.savez(out,tiles=tiles,good=good,fields=rows,source=[digest(path),digest(RU/film)])
    dest.with_suffix('.part').rename(dest)
    print('finished',key,len(rows),good.mean(),round(time.monotonic()-start,2),digest(dest),flush=True)

def views(film,rows,key,threads=3):
    start=time.monotonic()
    cap=cv.VideoCapture(str(film),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,threads])
    width,height,fps,count=map(lambda i:int(cap.get(i)),(3,4,5,7))
    print(key,width,height,fps,count,len(rows),flush=True)
    assert fps==25 and width in (1280,1920) and width*9==height*16
    assert rows[:,0].min()>=0 and rows[:,0].max()<count and (np.diff(rows[:,0])>=0).all()
    tiles=np.empty((len(rows),5,56,56,3),'u1')
    good=np.zeros((len(rows),5),bool)
    buf=deque(maxlen=9)
    last=-1
    for n,f in enumerate(np.unique(rows[:,0].astype(int))):
        a,b=np.searchsorted(rows[:,0],[f,f+1])
        while last<min(f+4,count-1):
            last+=1
            if last<f-4:
                assert cap.grab()
                continue
            ok,frame=cap.read()
            assert ok and int(cap.get(1))==last+1
            buf.append((last,frame))
        frames=dict(buf)
        part=rows[a:b].copy()
        part[:,3:]*=width/1920
        part[:,6]=np.clip(rows[a:b,6],8,60)*(width/1920)
        tiles[a:b,:]=sample(frames[f],part)[:,None]
        good[a:b,0]=True
        for i,row in enumerate(part,a):
            x,y=row[3:5]
            ox,oy=max(0,round(float(x))-80),max(0,round(float(y))-80)
            def gray(k):
                return cv.cvtColor(frames[k][oy:oy+160,ox:ox+160],cv.COLOR_BGR2GRAY)
            center=gray(f)
            pt=np.array([[x-ox,y-oy]],'f')
            for j,dt in enumerate((-4,-2,2,4),1):
                if f+dt not in frames:continue
                other=gray(f+dt)
                q,ok,err=cv.calcOpticalFlowPyrLK(center,other,pt,None,winSize=(19,19),maxLevel=2)
                if not ok.item() or err.item()>30 or np.linalg.norm(q-pt)>42:continue
                back,ok,_=cv.calcOpticalFlowPyrLK(other,center,q,None,winSize=(19,19),maxLevel=2)
                if not ok.item() or np.linalg.norm(back-pt)>1.25:continue
                addr=row[None].copy()
                addr[0,3:5]=q[0]+[ox,oy]
                tiles[i,j]=sample(frames[f+dt],addr)[0]
                good[i,j]=True
        if n%1500==0:print(key,n,f,b,round(time.monotonic()-start,2),flush=True)
    cap.release()
    return tiles,good

if __name__=='__main__':
    assert __debug__
    for key in sys.argv[1:]:run(key)
