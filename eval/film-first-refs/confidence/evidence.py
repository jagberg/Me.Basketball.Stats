"""Possible plays and their saved evidence for one finished run. Reads only that run's own files, never answers."""
import json,sys
from pathlib import Path
import numpy as np
F=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(F),str(F/'moments')]
import propose
from score_core_v3 import predictions
KINDS=('fga','ft','oreb','dreb','tov');POOL=dict(fga=('fga','ft'),ft=('fga','ft'),oreb=('oreb','dreb'),dreb=('oreb','dreb'),tov=('tov',))
SRC=('rim','rim-return','shot','recovery','control','ball','gap-ball','after-contact','pass')
NAMES=['bias','ruzzty','box','boxes']+['src '+s for s in SRC]+['near','near2','rise','above','credit same','credit other','unsure same','unsure other','rim gap','crowd']
UNSURE=lambda ty:'shot'if ty.endswith((' made',' missed'))else'reb'if ty in('OREB','DREB')else'tov'if ty in('Turnover','Touch','Pass','Steal')else''

def moments(run,g):
    """The proposal list of moments/propose.py for any run folder."""
    old=propose.folder;propose.folder=lambda *_:run;here=propose.HERE
    class Sink:
        def __truediv__(self,name):return self
        def write_text(self,s):self.rows=json.loads(s)
    propose.HERE=sink=Sink()
    try:propose.build(g,0)
    finally:propose.folder=old;propose.HERE=here
    return sink.rows

def ball(run,a,ruz):
    if not ruz:return{int(f):tuple(b[:2])for f,b in a['ball'].items()}
    with np.load(run/'proxy.lift.npz')as d:
        o=d['objects'];o=o[(o[:,1]==1)&(o[:,2]>.22)];return{int(r[0])*5:(r[3],r[4])for r in o[np.argsort(o[:,2])]}

def rows(run,ruz,M=None):
    """One row per possible play and kind: time, kind, features."""
    run=Path(run);a=json.loads((run/'analysis.json').read_text());P=predictions(a);M=M or moments(run,'S'if ruz else'N');B=ball(run,a,ruz)
    U=[(e['t'],UNSURE(e['type']))for e in a['events']if e.get('status')=='Uncertain'and e.get('type')];T=np.array([m['t']for m in M]);rim=np.array([m['t']for m in M if{'rim','rim-return'}&set(m['sources'])]or[-1e9]);out=[]
    for m in M:
        S=m['sources'];d=[];up=[]
        for f,x,y,w,h in m['boxes']:
            for df in(0,-1,1,-2,2):
                if f+df in B:
                    u,v=B[f+df];d.append(np.hypot(u-x,v-y)/h);up.append((y-v)/h if abs(u-x)<1.2*h else-1);break
        d.sort();base=[1,ruz,bool(m['boxes']),len(m['boxes'])/60]+[s in S for s in SRC]+[min(d[0]if d else 3,3),min(d[len(d)//4]if d else 3,3),max(up)-min(up)if len(up)>1 else 0,max(up,default=-1)]
        for k in KINDS:
            shot=k in('fga','ft')
            if shot and not{'rim','shot','rim-return'}&set(S)or k in('oreb','dreb')and not{'oreb','dreb'}&set(m['kinds'])or k=='tov'and'tov'not in m['kinds']:continue
            t=m['t']-(2 if ruz and shot else.96 if shot and'rim'not in S and'shot'not in S else 0);same=[abs(p['t']-t)for p in P if p['kind']in POOL[k]];rest=[abs(p['t']-t)for p in P if p['kind']not in POOL[k]];fam='shot'if shot else'reb'if k!='tov'else'tov'
            x=base+[min(same,default=9)<=1.5,min(rest,default=9)<=4,sum(abs(q-t)<=1.5 for q,z in U if z==fam),sum(abs(q-t)<=1.5 for q,z in U if z!=fam),min(float(abs(rim-m['t']).min()),4),int((abs(T-m['t'])<=3).sum())]
            out.append((t,k,np.array(x,float)))
    return P,out
