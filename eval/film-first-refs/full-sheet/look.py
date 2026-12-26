"""A closer look for a reader: look.py FILM START END STEP OUT.jpg [X0 Y0 X1 Y1]. Up to 12 stills; the box is in 1920 by 1080 film pixels."""
import sys
from pathlib import Path
import cv2,numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from pages import clock,stamp

if __name__=='__main__':
    film,a,b,step,out=Path(sys.argv[1]).expanduser(),*map(float,sys.argv[2:5]),sys.argv[5];box=[int(v) for v in sys.argv[6:10]] or [0,0,1920,1080]
    x0,y0,x1,y1=box;T=[t for t in np.arange(a,b+1e-6,max(step,.04))][:12];cap=cv2.VideoCapture(str(film));i=round(a*25);cap.set(1,i);C=[]
    cols=3 if (x1-x0)/(y1-y0)<2 else 2;w=1920//cols
    for t in T:
        while i<round(t*25):cap.grab();i+=1
        ok,im=cap.read();i+=1
        if ok:C.append(stamp(cv2.resize(im[y0:y1,x0:x1],(w,round((y1-y0)*w/(x1-x0))),interpolation=cv2.INTER_CUBIC),f'{int(t//60)}:{t%60:05.2f}',.7))
    while len(C)%cols:C.append(np.zeros_like(C[0]))
    cv2.imwrite(out,np.vstack([np.hstack(C[k:k+cols]) for k in range(0,len(C),cols)]),[1,90])
