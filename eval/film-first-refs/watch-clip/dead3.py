"""Exp-274 sheets. usage: dead3.py OUT"""
import json,random,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'moments'))
out=Path(sys.argv[1]);out.mkdir();sys.argv=['x','0']
import cv2,numpy as np
from reader import Reader
import ten as t
H=Path(__file__).resolve().parent;B=Path.home()/'Movies/GloryLeague/Development';rows=[dict(game=g,t=p['t'])for g in t.G for p in t.app(g)if p['kind']=='fga'];random.Random(273).shuffle(rows)
A={**json.loads((H/'out/dead-answers/1.json').read_text()),**json.loads((H/'out/dead-answers/2.json').read_text())};old=json.loads((H/'out/dead-key.json').read_text());rows=sorted(old,key=lambda r:(-(A[str(r['n'])]['dead']>=30),-A[str(r['n'])]['dead'],-A[str(r['n'])]['foulshot']))[:14];random.Random(274).shuffle(rows)
for n,r in enumerate(rows,1):
    g=r['game'];r['n']=n;nd=g in'ND';d=B/{'N':'full-maccabi/run233-N','D':'full-maccabi/run233-D','S':'ruzzty/run163-S','Q':'ruzzty/run163-Q'}[g];rd=Reader(str(d/'film.mp4')if nd else json.loads((d/'analysis.json').read_text())['video']);W,Hh,total=(int(rd.cap.get(i))for i in(3,4,7));z=W/(1280 if nd else 960);c=r['t']
    M=[m for m in json.loads((H/f'moments3/{g}3.json').read_text())if m['boxes']];b=np.array(sorted({tuple(q)for m in M if abs(m['t']-c)<=6 for q in m['boxes']}),float).reshape(-1,5);b=b[np.unique(b[:,0],return_index=True)[1]];b[:,0]-=3
    for page in(0,1):
        im=np.full((2180,1930,3),40,'u1');drawn=0
        for q in range(8):
            fr=round((c-2.0+.4*(q+8*page))*25);v=rd.get(fr)if 0<=fr<total else None
            if v is None:continue
            drawn+=1
            if len(b)and min(abs(b[:,0]-fr))<=12:
                x,y,bh=(float(np.interp(fr,b[:,0],b[:,i]))*z for i in(1,2,4));tip=(int(x),int(y-bh/2-.05*bh));w=int(.08*bh);cv2.fillPoly(v,[np.array([tip,(tip[0]-w,tip[1]-2*w),(tip[0]+w,tip[1]-2*w)])],(0,255,255))
            a=cv2.resize(v,(960,540),interpolation=cv2.INTER_AREA)
            for col,th in((0,0,0),5),((255,255,255),2):cv2.putText(a,str(q+1+8*page),(8,30),0,.9,col,th)
            Y,X=divmod(q,2);im[Y*545:Y*545+540,X*965:X*965+960]=a
        if drawn<8:print('short page',n,page,drawn)
        cv2.imwrite(str(out/f"{n:02}-{'35'if nd else'42'}-{'ab'[page]}.jpg"),im,[1,88])
(H/'out/dead3-key.json').write_text(json.dumps(rows));print(len(rows),'plays',{g:sum(r['game']==g for r in rows)for g in t.G})
