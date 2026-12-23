"""Exp-257. usage: native257.py"""
import sys;sys.argv=['x','3','4']
import numpy as np, pool2 as p
p.R[1]=p.load(1);sys.argv=['x','0']
import ten as t
t.K=0
app={g:t.app(g)for g in t.G};T={g:t.truth(g,t.REB)for g in t.G}
def cand(g,how):
    J=sorted([dict(r,k=k)for k in(1,3,4)for r in p.R[k]['reb']if r['g']==g],key=lambda r:-r['s']);out=[]
    for r in J:
        if r['side']not in('off','def')or any(abs(r['t']-o['t'])<=1.5 for o in out)or any(abs(r['t']-a['t'])<=1.5 for a in app[g]if a['kind']in t.REB):continue
        v=[max(q['s']for q in p.R[k]['reb']if q['g']==g and abs(q['t']-r['t'])<=1.5)for k in(1,3,4)if any(q['g']==g and abs(q['t']-r['t'])<=1.5 for q in p.R[k]['reb'])]
        out.append(dict(t=r['t'],kind='oreb'if r['side']=='off'else'dreb',s=max(v)if how=='max'else float(np.mean(v)),v=v))
    return out
real=lambda g,c:any(abs(c['t']-e['t'])<=1.5 and c['kind']==e['kind']for e in T[g])
if __name__=="__main__":
    t.score('app alone',lambda g:app[g])
    for how in('max','mean'):
        C={g:cand(g,how)for g in t.G}
        for g in t.G:print(how,g,[(f"{int(c['t']//60)}:{c['t']%60:05.2f}",c['kind'],round(c['s']),c['v'],'REAL'if real(g,c)else'')for c in sorted(C[g],key=lambda c:-c['s'])if c['s']>=40][:8])
        cut=next(c for c in range(50,105,5)if not any(x['s']>=c and not real(g,x)for g in'DSQ'for x in C[g]));print(how,'cut from D, S, Q:',cut)
        t.score(f'{how} cut {cut}',lambda g:app[g]+[dict(t=c['t'],kind=c['kind'])for c in C[g]if c['s']>=cut])
