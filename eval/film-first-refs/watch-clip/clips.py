"""Exp-246. Cut one marked clip per possible shot from the 1080p film. App environment. usage: clips.py OUT K GAME..."""
from pathlib import Path
import json,sys
import cv2,numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'shot-evidence'))
import finder as F
W,H=448,384
out,k=Path(sys.argv[1]),int(sys.argv[2]);assert k in(1,2)
for g in sys.argv[3:]:
    p=F.RUNS[g,k];c=F.load(p);film=json.loads((p/'baseline-benchmark.json').read_text())['source'] if(p/'baseline-benchmark.json').exists()else json.loads((p/'proxy.analysis.json').read_text())['video']
    cap=cv2.VideoCapture(film);small=cv2.VideoCapture(str(p/'proxy.mp4'));assert cap.get(3)==1920,film
    folder=out/f'{g}{k}';folder.mkdir(parents=True);rows=[];worst=0
    for n,(t,_)in enumerate(F.candidates(c)):
        f0=round(t*5);boxes={}
        for f in range(f0-6,f0+6):
            q=F.target(c,f)
            if q:boxes[f]=c['people'][f][q[0],2:6]
        if not boxes:continue
        fs=sorted(boxes);path=lambda f:np.array([np.interp(f,fs,[boxes[x][i]for x in fs])for i in range(4)])
        h=np.median([b[3]for b in boxes.values()])*2;ch=4.2*h;cw=ch*W/H;names=[]
        for j,f in enumerate(range(f0-5,f0+5)):
            if not 0<=f*5<cap.get(7):continue
            cap.set(cv2.CAP_PROP_POS_FRAMES,f*5);ok,im=cap.read();assert ok,(g,n,f)
            if j==0:
                small.set(cv2.CAP_PROP_POS_FRAMES,f);ok,s=small.read();assert ok
                worst=max(worst,float(np.abs(cv2.resize(im,(960,540),interpolation=cv2.INTER_AREA).astype(int)-s).mean()))
            x,y,w,bh=path(f)*2;tip=(int(x),int(y-bh/2-.06*h));s=int(.09*h)
            cv2.fillPoly(im,[np.array([tip,(tip[0]-s,tip[1]-2*s),(tip[0]+s,tip[1]-2*s)])],(0,255,255))
            cx=np.clip(path(f0)[0]*2,cw/2,1920-cw/2)if cw<1920 else 960;cy=np.clip(path(f0)[1]*2-.6*h,ch/2,1080-ch/2)if ch<1080 else 540
            crop=im[max(0,int(cy-ch/2)):int(cy+ch/2),max(0,int(cx-cw/2)):int(cx+cw/2)]
            name=f'{n:03}-{j}.jpg';cv2.imwrite(str(folder/name),cv2.resize(crop,(W,H),interpolation=cv2.INTER_AREA),[1,92]);names.append(name)
        rows.append(dict(id=n,t=t,frames=names))
    assert worst<8,('film and proxy disagree',worst)
    (folder/'clips.json').write_text(json.dumps(rows));print(g,k,len(rows),'clips, worst film-to-proxy difference',round(worst,2))
