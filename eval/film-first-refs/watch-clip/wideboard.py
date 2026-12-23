"""Exp-251. Rebound sheets for the moments exp-249 and exp-250 skipped because our player had no box there. Maccabi games only.
usage: wideboard.py K OUT   16 pictures as in cloudboard.py, 0.24 s apart, but a fixed view 800 px wide centred on the basket, no marker. Key out/wideboard-K-key.json"""
import json,random,re,sys
from pathlib import Path
import cv2,numpy as np
H=Path(__file__).resolve().parent;R=H.parent;K=int(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir();sys.path[:0]=[str(H),str(R/'moments')]
from reader import Reader
import json as j
rows=[]
for g in'ND':
    p=Path(re.search(r'^New output (.*)$',(R/f'frame-shift/logs/base-k{K}-{g}.log').read_text(),re.M)[1]);M=json.loads(((H/'moments3')if K==3 else R/'moments').joinpath(f'{g}{K}.json').read_text());rim=json.loads((p/'rim/windows.json').read_text());cred=[e['t']for e in json.loads((p/'analysis.json').read_text())['events']if e['type']in('OREB','DREB')]
    rd=Reader(str(p/'film.mp4'));W,Hh,total=(int(rd.cap.get(i))for i in(3,4,7))
    for i,m in enumerate(M):
        if m['boxes']or not{'oreb','dreb'}&set(m['kinds'])or any(abs(m['t']-c)<=1.5 for c in cred):continue
        w=min(rim,key=lambda w:abs(w['contact']+.96-m['t']))
        if abs(w['contact']+.96-m['t'])>2.5:print('no basket',g,m['t']);continue
        x0=int(np.clip(w['rim_x']-400,0,W-800));f0=round(m['t']*25);im=np.full((1800,2000,3),40,'u1')
        for c in range(16):
            f=f0+6*(c-8)
            if not 0<=f<total:continue
            a=rd.get(f)
            if a is None:continue
            a=cv2.resize(a[:720,x0:x0+800],(496,446),interpolation=cv2.INTER_AREA);y,x=divmod(c,4)
            for col,th in((0,0,0),5),((255,255,255),2):cv2.putText(a,str(c+1),(8,28),0,.8,col,th)
            im[y*450:y*450+446,x*500:x*500+496]=a
        rows.append((dict(game=g,id=i,t=m['t']-K/25),im))
random.Random(2510+K).shuffle(rows)
for n,(r,im)in enumerate(rows,1):r['n']=n;cv2.imwrite(str(out/f'{n:03}-35.jpg'),im,[1,92])
(H/f'out/wideboard-{K}-key.json').write_text(json.dumps([r for r,_ in rows]));print(len(rows),{g:sum(r['game']==g for r,_ in rows)for g in'ND'})
