"""Exp-254. One sheet per joined shot: did it go in, and was it a 2, a 3 or a free throw?  usage: detail.py K OUT
Top row: whole view, then two close views of our player around the release. Then 12 views of the basket, 0.24 s apart. No labels are read. Key out/detail-K-key.json"""
import json,random,re,sys
from pathlib import Path
import cv2,numpy as np
H=Path(__file__).resolve().parent;R=H.parent;K=int(sys.argv[1]);out=Path(sys.argv[2]);V=sys.argv[3]if len(sys.argv)>3 else'';out.mkdir();sys.argv=['x',str(K)];sys.path[:0]=[str(H)]
import join251 as j
from reader import Reader
def label(a,s):
    for col,th in((0,0,0),5),((255,255,255),2):cv2.putText(a,s,(8,30),0,.9,col,th)
    return a
def crop(im,cx,cy,w,h,W,Hh,size):
    w,h=int(min(w,W)),int(min(h,Hh));x=int(np.clip(cx-w/2,0,W-w));y=int(np.clip(cy-h/2,0,Hh-h));return cv2.resize(im[y:y+h,x:x+w],size,interpolation=cv2.INTER_AREA if w>size[0]else cv2.INTER_CUBIC)
rows=[]
for g in'NDQS':
    p=Path(re.findall(r'^New output (.*)$',(R/f'frame-shift/logs/base-k{K}-{g}.log').read_text(),re.M)[0]);A=json.loads((p/'analysis.json').read_text());nd=g in'ND'
    if nd:
        rim=[(w['contact'],w['rim_x'],180.)for w in json.loads((p/'rim/windows.json').read_text())];pos=np.array([[q['t'],q['x'],q['y'],130]for q in A['path']],float);film=str(p/'film.mp4')
    else:
        rim=[(r['t'],*r['hoop'])for r in json.loads((p/'proxy.rim.json').read_text())];pos=np.array([[q['t'],q['box'][0],q['box'][1],q['box'][3]]for q in A['positions']],float);film=A['video']
    rd=Reader(film);W,Hh,total=(int(rd.cap.get(i))for i in(3,4,7));z=W/(1280 if nd else 960)
    for i,(t,ft,src)in enumerate(j.join(g)):
        a=t+K/25;rel=a-1 if nd else a;near=[r for r in rim if(-.6<=r[0]-a<=.6 if nd else .2<=r[0]-a<=2.6)]or sorted(rim,key=lambda r:abs(r[0]-(rel+1)))[:1]
        c=min(near,key=lambda r:abs(r[0]-(rel+1)));exact=abs(c[0]-(rel+1))<=1.7;contact=c[0]if exact else rel+1
        im=np.full((1735,1980,3),40,'u1')
        def frame(s):
            f=int(np.clip(round(s*25),0,total-1));return rd.get(f)
        for q,s in enumerate((rel,rel-.32,rel+.08)):
            v=frame(s);n=np.argmin(abs(pos[:,0]-s))
            if v is None:continue
            if q==0 or abs(pos[n,0]-s)>1.5:b=cv2.resize(v,(656,371));y0=60
            else:b=crop(v,pos[n,1]*z,pos[n,2]*z+.1*pos[n,3]*z,4.4*pos[n,3]*z,3.3*pos[n,3]*z,W,Hh,(656,492));y0=0
            im[y0:y0+b.shape[0],q*660:q*660+656]=label(b,('whole','close a','close b')[q])
        for q in range(12):
            v=frame(contact-.44+.24*q)
            if v is None:continue
            if exact:b=crop(v,c[1]*z,c[2]*z+30*z,(430 if nd else 330)*z,(358 if nd else 275)*z,W,Hh,(491,409))
            else:   # no basket time near this shot: a wider view from our player towards the nearer end
                n=np.argmin(abs(pos[:,0]-rel));L=1280 if nd else 960;px=pos[n,1];b=crop(v,(px+(-.17 if px<L/2 else .17)*L)*z,.3*L*z*.72,.58*L*z,.483*L*z,W,Hh,(491,409))
            y,x=divmod(q,4);im[498+y*412:498+y*412+409,x*495:x*495+491]=label(b,str(q+1))
        rows.append((dict(game=g,i=i,t=t,ft=ft,src=src,exact=bool(exact)),im))
for r,im in rows:assert all((im[498+y*412:498+y*412+409,x*495:x*495+491]!=40).mean()>.5 for y in range(3)for x in range(4)),('blank',r)
random.Random(2540+K).shuffle(rows)
for n,(r,im)in enumerate(rows,1):r['n']=n;cv2.imwrite(str(out/f"{n:02}-{'35'if r['game']in'ND'else'42'}.jpg"),im,[1,91])
(H/f'out/detail{V}-{K}-key.json').write_text(json.dumps([r for r,_ in rows]));print(K,len(rows),'no basket time',[(r['game'],r['t'])for r,_ in rows if not r['exact']])
