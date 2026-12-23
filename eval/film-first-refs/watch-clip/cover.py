"""Exp-255. Cut turnover/steal/block/assist moments to those with the ball near our player, then cover them with as few 3.8 s sheets as possible. No labels used to choose; labels only count what survives.
usage: cover.py K [ratio]"""
import json,re,sys
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent;R=H.parent
def ball(g,k):
    p=Path(re.findall(r'^New output (.*)$',(R/f'frame-shift/logs/base-k{k}-{g}.log').read_text(),re.M)[0])
    if g in'ND':d=json.loads((p/'analysis.json').read_text())['ball'];return{int(f):[v]for f,v in d.items()}
    d=json.loads((p/'ball.json').read_text());return{int(f):[v['ball']]for f,v in d.items()if v.get('ball')}
def pick(g,k,ratio=1.2,span=1.3,B=None):
    M=json.loads((H/f'moments{k}/{g}{k}.json').read_text());B=ball(g,k)if B is None else B;keep=[]
    for m in M:
        if m['priority']=='reserve'or not m['boxes']or not{'tov','stl','blk'}&set(m['kinds']):continue
        b=np.array(m['boxes'],float);f0=round(m['t']*25);best=9
        for f in range(f0-40,f0+26):
            if f not in B or min(abs(b[:,0]-f))>12:continue
            x,y,h=(np.interp(f,b[:,0],b[:,q])for q in(1,2,4))
            for u,v,*_ in B[f]:best=min(best,np.hypot(u-x,v-y)/h)
        if best<=ratio:keep.append((m['t'],best,m['kinds']))
    ts=sorted(t for t,_,_ in keep);out=[];i=0
    while i<len(ts):
        c=ts[i]+span;out.append(c);i+=1
        while i<len(ts)and ts[i]<=c+span:i+=1
    return keep,out
if __name__=='__main__':
    k=int(sys.argv[1]);sys.path[:0]=[str(H)];sys.argv=['x','4'];import probe as p
    for g in'NDSQ':
        B=ball(g,k);E=[(e['t']+k/25,e['kind'])for e in p.F.runs.fs.ev.rows(g)[0]['events']if e['kind']in('tov','stl','blk')]
        for r in(.7,1.,1.5,99):
            keep,c=pick(g,k,r,B=B);print(k,g,'ball frames',len(B),'ratio',r,'moments',len(keep),'sheets',len(c),'lost',[(round(t,1),x)for t,x in E if all(abs(t-v)>1.6 for v in c)],'of',len(E))
