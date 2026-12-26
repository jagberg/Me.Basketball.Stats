"""Find moving ball-coloured shapes and net movement in the saved rim close-ups. Reads no answers."""
import sys
from pathlib import Path
import cv2,numpy as np
W=32;CX,CY=3*W,3*W
BASE=Path.home()/'Movies/GloryLeague/Development/ruzzty/rim-watch'

def run(folder):
    folder=Path(folder);rows=np.load(folder/'rows.npy');cap=cv2.VideoCapture(str(folder/'rim.mp4'));cv2.setNumThreads(1)
    ring=[];blobs=[];net=np.full(len(rows),np.nan,np.float32);last=-9;i=0
    frames=[]
    def flush(frames,ids):
        if len(frames)<8:return
        F=np.stack(frames);step=max(1,len(F)//40)
        for a in range(0,len(F),25):                       # still background from the surrounding four seconds
            lo,hi=max(0,a-38),min(len(F),a+63);bg=np.median(F[lo:hi:6],axis=0).astype(np.uint8)
            for j in range(a,min(a+25,len(F))):
                im=F[j];d=cv2.absdiff(im,bg).max(2);hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
                move=(d>22)
                hue=((hsv[...,0]<=24)|(hsv[...,0]>=172))&(hsv[...,1]>=50)&(hsv[...,2]>=60)
                m=cv2.morphologyEx((move&hue).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
                _,_,st,ce=cv2.connectedComponentsWithStats(m)
                for (x,y,w,h,s),(u,v) in zip(st[1:],ce[1:]):
                    if s>=45 and 7<=min(w,h) and max(w,h)<=30 and max(w,h)<2.4*min(w,h):
                        blobs.append((ids[j],(u-CX)/W,(v-CY)/W,w/W,h/W,s/(w*h),float(d[y:y+h,x:x+w].mean())))
                if j:
                    q=cv2.absdiff(im,F[j-1]).mean(2);box=q[CY+6:CY+34,CX-14:CX+14].mean();side=np.median([q[CY-20:CY+34,CX-80:CX-40].mean(),q[CY-20:CY+34,CX+40:CX+80].mean()])
                    net[ids[j]]=box-side
    ids=[]
    while True:
        ok,im=cap.read()
        if not ok:break
        jump=i and (rows[i,0]-rows[i-1,0]>4 or abs(rows[i,1]-rows[i-1,1])>600)
        if jump or len(frames)>=1500:flush(frames,ids);frames,ids=[],[]
        frames.append(im);ids.append(i);i+=1
    flush(frames,ids);assert i==len(rows),(i,len(rows))
    np.savez_compressed(folder/'ball.npz',blobs=np.array(blobs,np.float32),net=net);return folder.name,len(rows),len(blobs)

if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as x:print(*x.map(run,sys.argv[1:] or sorted(BASE.glob('2026-*'))),sep='\n')
