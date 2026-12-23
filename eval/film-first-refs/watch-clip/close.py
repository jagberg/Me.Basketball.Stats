"""Exp-247. Closer view: crop follows #42 along the cheapest path through all nearby bodies. App environment, no labels.
usage: close.py CLIPS K GAME...   reads CLIPS/{game}{k}/clips.json and only.json, writes CLIPS/{game}{k}c/"""
from pathlib import Path
import json,sys
import cv2,numpy as np
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent/'shot-evidence'))
import finder as F
N=448


def path(c,f0,lo=-5,hi=6):
    """One body per tick. Pays for unlike kit, for leaving the linked whole seconds and for sudden moves."""
    ticks=[f for f in range(f0+lo,f0+hi)if f in c['people']];best=[];back=[]
    for n,f in enumerate(ticks):
        r=c['people'][f];cost=1.2*(1-r[:,12])+2*(r[:,11]>=.06)
        q=c['link'].get(f//5)if f%5==0 else None
        if q:cost=cost+3*np.minimum(np.hypot(r[:,2]-q['box'][0],r[:,3]-q['box'][1])/q['box'][3],1.5)
        if n:
            p=c['people'][ticks[n-1]];d=np.hypot(r[:,None,2]-p[None,:,2],r[:,None,3]-p[None,:,3])/r[:,None,5]
            # The camera pans: take out the typical shift between the two pictures.
            i=d.argmin(1);good=d[np.arange(len(r)),i]<1;sh=np.median((r-p[i])[good][:,2:4],0)if good.sum()>=4 else np.zeros(2)
            d=np.hypot(r[:,None,2]-p[None,:,2]-sh[0],r[:,None,3]-p[None,:,3]-sh[1])/r[:,None,5]
            z=best[-1][None]+2*np.minimum(d,2)+.5*np.abs(np.log(r[:,None,5]/p[None,:,5]));back.append(z.argmin(1));cost=cost+z.min(1)
        best.append(cost)
    if not best:return {}
    i=int(best[-1].argmin());out={ticks[-1]:c['people'][ticks[-1]][i,2:6]}
    for n in range(len(ticks)-1,0,-1):
        i=int(back[n-1][i]);out[ticks[n-1]]=c['people'][ticks[n-1]][i,2:6]
    return out


if __name__=='__main__':
    root,k=Path(sys.argv[1]),int(sys.argv[2]);assert k in(1,2)
    for g in sys.argv[3:]:
        p=F.RUNS[g,k];c=F.load(p);src=root/f'{g}{k}';only=set(json.loads((src/'only.json').read_text()));out=root/f'{g}{k}c';out.mkdir()
        film=json.loads((p/'proxy.analysis.json').read_text())['video'];cap=cv2.VideoCapture(film);assert cap.get(3)==1920;rows=[]
        for r in json.loads((src/'clips.json').read_text()):
            if r['id']not in only:continue
            f0=round(r['t']*5);b=path(c,f0);fs=sorted(b)
            if not fs:continue
            at=lambda f:np.array([np.interp(f,fs,[b[x][i]for x in fs])for i in range(4)])*2
            h=float(np.median([v[3]for v in b.values()]))*2;side=int(min(2.8*h,1080));names=[]
            for j,f in enumerate(range(f0-4,f0+6)):
                if not 0<=f*5<cap.get(7):continue
                cap.set(cv2.CAP_PROP_POS_FRAMES,f*5);ok,im=cap.read();assert ok
                x,y,w,bh=at(f);tip=(int(x),int(y-bh/2-.05*h));s=int(.07*h)
                cv2.fillPoly(im,[np.array([tip,(tip[0]-s,tip[1]-2*s),(tip[0]+s,tip[1]-2*s)])],(0,255,255))
                x0=int(np.clip(x-side/2,0,1920-side));y0=int(np.clip(y-.45*h-side/2,0,1080-side))
                name=f"{r['id']:03}-{j}.jpg";cv2.imwrite(str(out/name),cv2.resize(im[y0:y0+side,x0:x0+side],(N,N),interpolation=cv2.INTER_AREA),[1,92]);names.append(name)
            rows.append(dict(id=r['id'],t=r['t'],frames=names))
        (out/'clips.json').write_text(json.dumps(rows));print(g,k,len(rows))
