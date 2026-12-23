"""Exp-259. usage: two.py make K OUT | two.py score K ANSWERS.json"""
import json,random,sys
from pathlib import Path
import numpy as np
mode,K,P=sys.argv[1],int(sys.argv[2]),Path(sys.argv[3]);H=Path(__file__).resolve().parent;R=H.parent;KEY=H/f'out/two-{K}-key.json'
if mode=='make':
    import re,cv2
    P.mkdir();sys.argv=['x',str(K)]
    import ten as t
    from reader import Reader
    keep=[]
    for g in t.G:
        old=[a['t']for a in t.app(g)if a['kind']in t.REB];used=[]
        for r in sorted((r for r in t.j.reb if r['game']==g and r['reb']>=40),key=lambda r:-r['reb']):
            if all(abs(r['t']-v)>1.5 for v in old+used):used.append(r['t']);keep.append(dict(game=g,t=r['t'],first=r['reb']))
    random.Random(2590+K).shuffle(keep)
    for n,r in enumerate(keep,1):
        r['n']=n;g=r['game'];nd=g in'ND';d=Path(re.findall(r'^New output (.*)$',(R/f'frame-shift/logs/base-k{K}-{g}.log').read_text(),re.M)[0]);A=json.loads((d/'analysis.json').read_text());rd=Reader(str(d/'film.mp4')if nd else A['video']);W,Hh,total=(int(rd.cap.get(i))for i in(3,4,7));z=W/(1280 if nd else 960);c=r['t']+K/25
        M=[m for m in json.loads((H/f'moments{K}/{g}{K}.json').read_text())if m['boxes']];b=np.array(sorted({tuple(q)for m in M if abs(m['t']-c)<=4 for q in m['boxes']}),float);b=b[np.unique(b[:,0],return_index=True)[1]];h=float(np.median(b[:,4]))*z;s=int(min(3.6*h,Hh))
        for page in(0,1):
            im=np.full((2000,2000,3),40,'u1')
            for q in range(16):
                f=round((c-2.4+.12*(q+16*page))*25);v=rd.get(f)if 0<=f<total else None
                if v is None:continue
                x,y,bh=(float(np.interp(f,b[:,0],b[:,i]))*z for i in(1,2,4))
                if min(abs(b[:,0]-f))<=12:
                    tip=(int(x),int(y-bh/2-.05*h));w=int(.07*h);cv2.fillPoly(v,[np.array([tip,(tip[0]-w,tip[1]-2*w),(tip[0]+w,tip[1]-2*w)])],(0,255,255))
                x0=int(np.clip(x-s/2,0,W-s));y0=int(np.clip(y-.7*h-s/2,0,Hh-s));a=cv2.resize(v[y0:y0+s,x0:x0+s],(496,496),interpolation=cv2.INTER_AREA if s>496 else cv2.INTER_CUBIC)
                for col,th in((0,0,0),5),((255,255,255),2):cv2.putText(a,str(q+1+16*page),(8,30),0,.9,col,th)
                Y,X=divmod(q,4);im[Y*500:Y*500+496,X*500:X*500+496]=a
            assert(im!=40).mean()>.6,(n,page);cv2.imwrite(str(P/f"{n:02}-{'35'if nd else'42'}-{'ab'[page]}.jpg"),im,[1,90])
    KEY.write_text(json.dumps(keep));print(K,len(keep),'plays')
else:
    A={int(k):v for k,v in json.loads(P.read_text()).items()};key=json.loads(KEY.read_text());assert set(A)=={r['n']for r in key};sys.argv=['x',str(K)]
    import details as d
    t=d.t;add={g:[]for g in t.G}
    for r in key:
        a=A[r['n']];g=r['game'];e=t.near(r['t'],t.truth(g,t.REB),t.REB)
        print(r['n'],g,f"{int(r['t']//60)}:{r['t']%60:05.2f}",'first',r['first'],'second',a['reb'],a['side'],'REAL '+e['kind']if e else'-',a['why'][:120])
        if a['reb']>=80 and a['side']in('off','def'):add[g].append(dict(t=r['t'],kind='oreb'if a['side']=='off'else'dreb'))
    app={g:t.app(g)for g in t.G};base=lambda g:[p for p in app[g]if p['kind']in t.REB]
    for name,f in(('one look at 80',lambda g:t.boards(g,app[g])),('two looks',lambda g:base(g)+add[g])):
        hit=n=0
        for g in t.G:
            Q=f(g);n+=len(Q)
            for e in t.truth(g,t.REB):
                p=t.near(e['t'],Q,t.REB)
                if p:hit+=p['kind']==e['kind']
        print(name,'right',hit,'of 17, other credits',n-hit);t.score(name,lambda g:[p for p in app[g]if p['kind']not in t.SHOT+t.REB]+t.shots(g,app[g],d.look('app'))+f(g))
