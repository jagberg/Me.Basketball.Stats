"""Turn two or more runs of one game into a confidence for each play and stat, and a short list of clips to check. Reads no answers."""
import numpy as np
from evidence import KINDS,NAMES
NC=NAMES.index('credit same');STAT={'points':('fga','ft'),'fg%':('fga',),'3pt%':('fga',),'ft%':('ft',),'oreb':('oreb',),'dreb':('dreb',),'tov':('tov',)}
UNRATED=('ast','stl','blk')
near=lambda p,rows,tol=1.5:any(q['kind']==p['kind']and abs(q['t']-p['t'])<=tol for q in rows)
def merge(helpers):
    """Every play the other runs credit, once."""
    out=[]
    for P in helpers:out+=[p for p in P if p['kind']in KINDS and not near(p,out)]
    return out
def chance(w,x):return float(1/(1+np.exp(-(w['b']+((x-np.array(w['m']))/np.array(w['s']))@np.array(w['w'])))))
def hidden(main,rows,helpers,m):
    """Possible missed plays: (time, kind, chance)."""
    known=[p for p in main if p['kind']in KINDS];extra=[(p['t'],p['kind'],m['extra'][p['kind']])for p in merge(helpers)if not near(p,known)];out=list(extra)
    for k in KINDS:
        r=sorted(((min(.9,chance(m['w'][k],x)*m['scale'][k]),t)for t,q,x in rows if q==k and x[NC]==0),reverse=True);kept=[t for t,q,_ in extra if q==k]
        for p,t in r:
            if all(abs(t-q)>2 for q in kept):kept.append(t);out.append((t,k,p))
    return out
def assess(main,rows,helpers,m):
    pool=merge(helpers);plays=[dict(p,chance=1-m['bad']['both'if near(p,pool)else'one'][p['kind']])for p in main if p['kind']in KINDS];H=hidden(main,rows,helpers,m)
    stats={}
    for s,ks in STAT.items():stats[s]=float(np.prod([p['chance']for p in plays if p['kind']in ks]+[1-c for _,k,c in H if k in ks]))
    return dict(plays=plays,stats=stats,doubts=[(p['t'],p['kind'],1-p['chance'],'credited')for p in plays]+[(t,k,c,'missing')for t,k,c in H])
def clips(doubts,n,half=4):
    """The n eight-second clips with the most doubt in them."""
    A=[(t,1-np.prod([1-c for q,_,c,_ in doubts if abs(q-t)<=half-.5]))for t,_,_,_ in doubts];out=[]
    for t,c in sorted(A,key=lambda r:-r[1]):
        if len(out)<n and all(abs(t-q)>half for q,_ in out):out.append((t,float(c)))
    return out
