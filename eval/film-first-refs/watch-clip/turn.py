"""Exp-255. Sheets for turnovers, steals, blocks and assists. usage: turn.py K OUT NRANDOM   (NRANDOM = all for every sheet)
16 views 0.25 s apart that follow our player, plus 4 close views. A trial set takes the sheet nearest each reviewed play plus random others (seeded); the key says which."""
import json,random,re,sys
from pathlib import Path
import cv2,numpy as np
H=Path(__file__).resolve().parent;R=H.parent;K=int(sys.argv[1]);out=Path(sys.argv[2]);NR=sys.argv[3];out.mkdir();sys.argv=['x','4'];sys.path[:0]=[str(H)]
import probe as p,cover
from reader import Reader
def label(a,s):
    for col,th in((0,0,0),5),((255,255,255),2):cv2.putText(a,s,(8,30),0,.9,col,th)
    return a
rows=[]
for g in'NDSQ':
    _,c=cover.pick(g,K,99,B={-10**6:[(0,0)]}|{f:[(0,0)]for f in range(0,1)})if 0 else(None,None)
    M=[m['t']for m in json.loads((H/f'moments{K}/{g}{K}.json').read_text())if m['priority']!='reserve'and m['boxes']and{'tov','stl','blk'}&set(m['kinds'])];M.sort();c=[];i=0
    while i<len(M):
        v=M[i]+1.3;c.append(v);i+=1
        while i<len(M)and M[i]<=v+1.3:i+=1
    rows+=[dict(game=g,t=v-K/25)for v in c]
E={g:[(e['t'],e['kind'])for e in p.F.runs.fs.ev.rows(g)[0]['events']if e['kind']in('tov','stl','blk')]for g in'NDSQ'}
print('all sheets',len(rows))
if NR!='all':
    must=[]
    for g in E:
        for t,k in E[g]:
            r=min((r for r in rows if r['game']==g),key=lambda r:abs(r['t']-t));r.setdefault('real',[]).append([t,k]);must.append(r)
    must=[r for r in rows if'real'in r];rest=[r for r in rows if'real'not in r and all(abs(r['t']-t)>3 for t,_ in E[r['game']])];rows=must+random.Random(2550+K).sample(rest,int(NR))
rows.sort(key=lambda r:(r['game'],r['t']));sheets=[]
for g in'NDSQ':
    d=Path(re.findall(r'^New output (.*)$',(R/f'frame-shift/logs/base-k{K}-{g}.log').read_text(),re.M)[0]);A=json.loads((d/'analysis.json').read_text());nd=g in'ND'
    pos=np.array([[q['t'],q['x'],q['y'],130]for q in A['path']]if nd else[[q['t'],*q['box'][:2],q['box'][3]]for q in A['positions']],float);rd=Reader(str(d/'film.mp4')if nd else A['video']);W,Hh,total=(int(rd.cap.get(i))for i in(3,4,7));z=W/(1280 if nd else 960)
    M=[m for m in json.loads((H/f'moments{K}/{g}{K}.json').read_text())if m['boxes']]
    for r in(r for r in rows if r['game']==g):
        c=r['t']+K/25;b=np.array(sorted({tuple(q)for m in M if abs(m['t']-c)<=4 for q in m['boxes']}),float);b=b[np.unique(b[:,0],return_index=True)[1]];h=float(np.median(b[:,4]))*z;side=int(min(5.5*h,Hh));im=np.full((2000,2000,3),40,'u1')
        for q in range(16):
            f=round((c-1.95+.25*q)*25)
            v=rd.get(f)if 0<=f<total else None
            if v is None:continue
            x,y,bh=(float(np.interp(f,b[:,0],b[:,i]))*z for i in(1,2,4));raw=v.copy()
            if min(abs(b[:,0]-f))<=12:
                tip=(int(x),int(y-bh/2-.05*h));w=int(.07*h);cv2.fillPoly(v,[np.array([tip,(tip[0]-w,tip[1]-2*w),(tip[0]+w,tip[1]-2*w)])],(0,255,255))
            crop=lambda s,a,N:(lambda x0,y0:cv2.resize(a[y0:y0+s,x0:x0+s],(N,N),interpolation=cv2.INTER_AREA if s>N else cv2.INTER_CUBIC))(int(np.clip(x-s/2,0,W-s)),int(np.clip(y-.3*h-s/2,0,Hh-s)))
            a=label(crop(side,v,396),str(q+1));Y,X=divmod(q,4);im[Y*400:Y*400+396,X*400:X*400+396]=a
            if q%4==1:im[1600:1996,(q//4)*400:(q//4)*400+396]=label(crop(int(min(1.4*h,Hh)),raw,396),'close '+'abcd'[q//4])
        sheets.append((r,im[:, :1600]))
random.Random(2560+K).shuffle(sheets)
for n,(r,im)in enumerate(sheets,1):r['n']=n;cv2.imwrite(str(out/f"{n:03}-{'35'if r['game']in'ND'else'42'}.jpg"),im,[1,90])
(H/f"out/turn-{K}-{NR}-key.json").write_text(json.dumps([r for r,_ in sheets]));print(len(sheets),[(r['n'],r['game'],round(r['t'],1),r['real'])for r,_ in sheets if'real'in r])
