"""Exp-270 to 272 sheets. usage: wide.py OUT"""
import json,random,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'moments'))
out=Path(sys.argv[1]);out.mkdir();sys.argv=['x','w263']
import cv2,numpy as np
from reader import Reader
import fuse262 as f
t=f.t;H=Path(__file__).resolve().parent;R=H.parent;K=3;pick={g:[f.best([x for x in t.G if x!=g],w)for w in('shot','reb')]for g in t.G};seen=json.loads((H/'out/dest-key.json').read_text())
make=[]
for g in t.G:
    for p in f.full(g,*pick[g]):
        if p['kind']not in t.SHOT or any(r['game']==g and abs(r['t']-p['t'])<=1.5 for r in seen):continue
        v=[q['made']for k in(1,2,3,4)for q in f.ph.R[k][g]if q['kind']in t.SHOT and abs(q['t']-p['t'])<=1.5 and q.get('made')is not None];d=[r['made']for r in f.det if r['g']==g and abs(r['t']-p['t'])<=1.5]
        if len({bool(x)for x in v}|{x>50 for x in d})!=1 or any(20<x<80 for x in d):make.append(dict(game=g,t=p['t'],type='make'))
key=json.loads((H/'out/closer-3-key.json').read_text());A={}
for q in(H/'out/closer-answers').glob('*.json'):A.update({int(k):v for k,v in json.loads(q.read_text()).items()})
poss=[dict(game=r['game'],t=r['t'],type='poss')for r in key if max(A[r['n']][k]for k in('tov','stl','blk'))>=20]
reb=[]
for g in t.G:
    a,b,c=pick[g][1]
    reb+=[dict(game=g,t=q['t'],type='reb')for q in f.C[g,'reb']if abs(a*q['n']+b*q['j']-c)<=1.5]
print(len(make),len(poss),len(reb),{g:pick[g][1]for g in t.G})
def sheets(rows,name,lead,step,seed):
    (out/name).mkdir();random.Random(seed).shuffle(rows)
    for n,r in enumerate(rows,1):
        g=r['game'];r['n']=n;nd=g in'ND';d=Path(re.findall(r'^New output (.*)$',(R/f'frame-shift/logs/base-k3-{g}.log').read_text(),re.M)[0]);J=json.loads((d/'analysis.json').read_text());rd=Reader(str(d/'film.mp4')if nd else J['video']);W,Hh,total=(int(rd.cap.get(i))for i in(3,4,7));z=W/(1280 if nd else 960);c=r['t']+K/25
        M=[m for m in json.loads((H/f'moments3/{g}3.json').read_text())if m['boxes']];b=np.array(sorted({tuple(q)for m in M if abs(m['t']-c)<=4 for q in m['boxes']}),float).reshape(-1,5);b=b[np.unique(b[:,0],return_index=True)[1]]
        for page in(0,1):
            im=np.full((2180,1930,3),40,'u1');drawn=0
            for q in range(8):
                fr=round((c-lead+step*(q+8*page))*25);v=rd.get(fr)if 0<=fr<total else None
                if v is None:continue
                drawn+=1
                if len(b)and min(abs(b[:,0]-fr))<=12:
                    x,y,bh=(float(np.interp(fr,b[:,0],b[:,i]))*z for i in(1,2,4));tip=(int(x),int(y-bh/2-.05*bh));w=int(.08*bh);cv2.fillPoly(v,[np.array([tip,(tip[0]-w,tip[1]-2*w),(tip[0]+w,tip[1]-2*w)])],(0,255,255))
                a=cv2.resize(v,(960,540),interpolation=cv2.INTER_AREA)
                for col,th in((0,0,0),5),((255,255,255),2):cv2.putText(a,str(q+1+8*page),(8,30),0,.9,col,th)
                Y,X=divmod(q,2);im[Y*545:Y*545+540,X*965:X*965+960]=a
            assert drawn>=5,(r,page,drawn);cv2.imwrite(str(out/name/f"{n:02}-{'35'if nd else'42'}-{'ab'[page]}.jpg"),im,[1,88])
    (H/f'out/wide-{name}-key.json').write_text(json.dumps(rows))
if '--count'not in sys.argv and out.name!='count':
    sheets(make,'make',.6,.2,2701);sheets(poss+reb,'poss',1.6,.24,2711)
