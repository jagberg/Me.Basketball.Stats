"""Exp-269 sheets. usage: dest.py OUT"""
import json,random,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'moments'))
out=Path(sys.argv[1]);out.mkdir()
import cv2,numpy as np
from reader import Reader
H=Path(__file__).resolve().parent;R=H.parent;K=3
A2={int(k):v for k,v in json.loads((H/'out/shot2-answers/1.json').read_text()).items()};rows=[dict(r,old=r['n'])for r in json.loads((H/'out/shot2-3-key.json').read_text())if A2[r['n']]['shot']>=60];random.Random(269).shuffle(rows)
for n,r in enumerate(rows,1):
    g=r['game'];r['n']=n;nd=g in'ND';d=Path(re.findall(r'^New output (.*)$',(R/f'frame-shift/logs/base-k3-{g}.log').read_text(),re.M)[0]);A=json.loads((d/'analysis.json').read_text());rd=Reader(str(d/'film.mp4')if nd else A['video']);W,Hh,total=(int(rd.cap.get(i))for i in(3,4,7));z=W/(1280 if nd else 960);c=r['t']+K/25
    M=[m for m in json.loads((H/f'moments3/{g}3.json').read_text())if m['boxes']];b=np.array(sorted({tuple(q)for m in M if abs(m['t']-c)<=4 for q in m['boxes']}),float);b=b[np.unique(b[:,0],return_index=True)[1]]
    for page in(0,1):
        im=np.full((2180,1930,3),40,'u1');drawn=0
        for q in range(8):
            f=round((c-.6+.2*(q+8*page))*25);v=rd.get(f)if 0<=f<total else None
            if v is None:continue
            drawn+=1
            if min(abs(b[:,0]-f))<=12:
                x,y,bh=(float(np.interp(f,b[:,0],b[:,i]))*z for i in(1,2,4));tip=(int(x),int(y-bh/2-.05*bh));w=int(.08*bh);cv2.fillPoly(v,[np.array([tip,(tip[0]-w,tip[1]-2*w),(tip[0]+w,tip[1]-2*w)])],(0,255,255))
            a=cv2.resize(v,(960,540),interpolation=cv2.INTER_AREA)
            for col,th in((0,0,0),5),((255,255,255),2):cv2.putText(a,str(q+1+8*page),(8,30),0,.9,col,th)
            Y,X=divmod(q,2);im[Y*545:Y*545+540,X*965:X*965+960]=a
        assert drawn>=6,(r,page,drawn);cv2.imwrite(str(out/f"{n:02}-{'35'if nd else'42'}-{'ab'[page]}.jpg"),im,[1,88])
(H/'out/dest-key.json').write_text(json.dumps(rows));print(len(rows),'plays')
