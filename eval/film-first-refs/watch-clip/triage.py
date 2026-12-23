"""Exp-265. Cheap whole-game first pass for turnovers, steals and blocks: six moments a sheet, eight views each, 0.4 s apart. usage: triage.py K GAME OUT   (then: triage.py K merge OUT)"""
import json,random,re,sys
from pathlib import Path
import cv2,numpy as np
H=Path(__file__).resolve().parent;R=H.parent;sys.path[:0]=[str(R/'moments')]
K=int(sys.argv[1]);g=sys.argv[2];out=Path(sys.argv[3])
if g=='merge':
    rows=[dict(r,src=f'{G}-{i:04}.jpg')for G in'NDSQ'for i,r in enumerate(json.loads((out/f'{G}.json').read_text()))];random.Random(2650+K).shuffle(rows);rows.sort(key=lambda r:r['game']in'SQ');key=[];n=0
    for kit in(35,42):
        L=[r for r in rows if(r['game']in'ND')==(kit==35)]
        for i in range(0,len(L),6):
            n+=1;im=np.full((1512,2000,3),40,'u1')
            for q,r in enumerate(L[i:i+6]):
                s=cv2.imread(str(out/r['src']));cv2.putText(s,'ABCDEF'[q],(6,40),0,1.3,(0,0,0),8);cv2.putText(s,'ABCDEF'[q],(6,40),0,1.3,(0,255,255),3);im[q*252:q*252+248]=s;key.append(dict(r,sheet=n,row='ABCDEF'[q]))
            cv2.imwrite(str(out/f'sheet-{n:03}-{kit}.jpg'),im,[1,92])
    (H/f'out/triage-{K}-key.json').write_text(json.dumps(key));print('sheets',n,'moments',len(key));sys.exit()
from reader import Reader
d=Path(re.findall(r'^New output (.*)$',(R/f'frame-shift/logs/base-k{K}-{g}.log').read_text(),re.M)[0]);A=json.loads((d/'analysis.json').read_text());nd=g in'ND'
rd=Reader(str(d/'film.mp4')if nd else A['video']);W,Hh,total=(int(rd.cap.get(i))for i in(3,4,7));z=W/(1280 if nd else 960)
M=[m for m in json.loads((H/f'moments{K}/{g}{K}.json').read_text())if m['boxes']];U=sorted(m['t']for m in M if m['priority']!='reserve'and{'tov','stl','blk'}&set(m['kinds']));C=[];i=0
while i<len(U):
    v=U[i]+1.3;C.append(v);i+=1
    while i<len(U)and U[i]<=v+1.3:i+=1
rows=[];out.mkdir(exist_ok=True)
for c in C:
    b=np.array(sorted({tuple(q)for m in M if abs(m['t']-c)<=4 for q in m['boxes']}),float);b=b[np.unique(b[:,0],return_index=True)[1]];h=float(np.median(b[:,4]))*z;s=int(min(4*h,Hh));im=np.full((248,2000,3),40,'u1')
    for q in range(8):
        f=round((c-1.4+.4*q)*25);v=rd.get(f)if 0<=f<total else None
        if v is None:continue
        x,y,bh=(float(np.interp(f,b[:,0],b[:,i]))*z for i in(1,2,4))
        if min(abs(b[:,0]-f))<=12:
            tip=(int(x),int(y-bh/2-.05*h));w=int(.07*h);cv2.fillPoly(v,[np.array([tip,(tip[0]-w,tip[1]-2*w),(tip[0]+w,tip[1]-2*w)])],(0,255,255))
        x0=int(np.clip(x-s/2,0,W-s));y0=int(np.clip(y-.4*h-s/2,0,Hh-s));im[:,q*250:q*250+248]=cv2.resize(v[y0:y0+s,x0:x0+s],(248,248),interpolation=cv2.INTER_AREA if s>248 else cv2.INTER_CUBIC)
    cv2.imwrite(str(out/f'{g}-{len(rows):04}.jpg'),im,[1,94]);rows.append(dict(game=g,t=c-K/25))
(out/f'{g}.json').write_text(json.dumps(rows));print(g,len(rows))
