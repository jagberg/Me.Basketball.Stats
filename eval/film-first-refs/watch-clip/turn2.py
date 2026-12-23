"""Exp-264. Closer second look for turnovers, steals and blocks. usage: turn2.py OUT
Two pages per play: 16 views 0.12 s apart each, tighter crop, our player marked. k = 3 film."""
import json,random,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'moments'))
out=Path(sys.argv[1]);out.mkdir()
import cv2,numpy as np
from reader import Reader
H=Path(__file__).resolve().parent;R=H.parent
K=3;S=json.loads((H/'out/turn-3-71-key.json').read_text());A={}
for f in(H/'out/turn3-answers').glob('*.json'):A.update({int(k):v for k,v in json.loads(f.read_text()).items()})
top=lambda r:max(A[r['n']][k]for k in('tov','stl','blk'))
rows=[dict(r,first=top(r))for r in S if'real'in r]+[dict(r,first=top(r))for r in sorted((r for r in S if'real'not in r),key=top,reverse=True)[:13]]
random.Random(2641).shuffle(rows);keep=[]
for r in rows:
    g=r['game'];nd=g in'ND';d=Path(re.findall(r'^New output (.*)$',(R/f'frame-shift/logs/base-k3-{g}.log').read_text(),re.M)[0]);A=json.loads((d/'analysis.json').read_text());rd=Reader(str(d/'film.mp4')if nd else A['video']);W,Hh,total=(int(rd.cap.get(i))for i in(3,4,7));z=W/(1280 if nd else 960);c=r['t']+K/25
    M=[m for m in json.loads((H/f'moments3/{g}3.json').read_text())if m['boxes']];b=np.array(sorted({tuple(q)for m in M if abs(m['t']-c)<=4 for q in m['boxes']}),float)
    if not len(b):print('no boxes',r);continue
    b=b[np.unique(b[:,0],return_index=True)[1]];h=float(np.median(b[:,4]))*z;s=int(min(3.6*h,Hh));r['n']=len(keep)+1;keep.append(r)
    for page in(0,1):
        im=np.full((2000,2000,3),40,'u1')
        for q in range(16):
            f=round((c-1.9+.12*(q+16*page))*25);v=rd.get(f)if 0<=f<total else None
            if v is None:continue
            x,y,bh=(float(np.interp(f,b[:,0],b[:,i]))*z for i in(1,2,4))
            if min(abs(b[:,0]-f))<=12:
                tip=(int(x),int(y-bh/2-.05*h));w=int(.07*h);cv2.fillPoly(v,[np.array([tip,(tip[0]-w,tip[1]-2*w),(tip[0]+w,tip[1]-2*w)])],(0,255,255))
            x0=int(np.clip(x-s/2,0,W-s));y0=int(np.clip(y-.7*h-s/2,0,Hh-s));a=cv2.resize(v[y0:y0+s,x0:x0+s],(496,496),interpolation=cv2.INTER_AREA if s>496 else cv2.INTER_CUBIC)
            for col,th in((0,0,0),5),((255,255,255),2):cv2.putText(a,str(q+1+16*page),(8,30),0,.9,col,th)
            Y,X=divmod(q,4);im[Y*500:Y*500+496,X*500:X*500+496]=a
        cv2.imwrite(str(out/f"{r['n']:02}-{'35'if nd else'42'}-{'ab'[page]}.jpg"),im,[1,90])
(H/'out/turn2-3-key.json').write_text(json.dumps(keep));print(len(keep),'plays')
