"""Exp-256, all pairs, three ways to combine: zero = missing sheet counts 0, seen = mean of sheets that exist, max. usage: pool3.py"""
import sys;sys.argv=['x','3','4']
import pool2 as p
import numpy as np
for k in(1,2):p.R[k]=p.load(k)
def make(how):
    def pooled(ks,g,what,kinds,tol=1.5):
        J=sorted([r for k in ks for r in p.R[k][what]if r['g']==g],key=lambda r:-r['s']);out=[]
        for r in J:
            if any(abs(r['t']-o[0])<=tol for o in out):continue
            v=[max((q['s']for q in p.R[k][what]if q['g']==g and abs(q['t']-r['t'])<=tol),default=None)for k in ks];s=[x or 0 for x in v]if how=='zero'else[x for x in v if x is not None];out.append((r['t'],float(max(s)if how=='max'else np.mean(s)),r))
        return out
    return pooled
def tot(f,kinds):
    r=[p.grade([t for t in p.R[3]['truth'][g]if t['kind']in kinds],f(g),0)for g in'NDSQ'];return sum(v[0]for v in r),sum(v[2]for v in r)
for name,kinds,singles,pairs,cuts in(('boards',p.REB,(1,3,4),((1,3),(1,4),(3,4),(1,3,4)),(70,80,90)),('shots',p.SHOT,(2,3,4),((2,3),(2,4),(3,4),(2,3,4)),(80,90,95))):
    for how in('single','zero','seen','max'):
        p.pooled=make('seen'if how=='single'else how)
        for c in cuts:
            res=[(ks,tot((lambda g:p.boards(ks,g,c))if name=='boards'else(lambda g:p.shots(ks,g,c,[b['t']for b in(p.boards(ks,g,80)if 2 not in ks else[q for q in p.union(ks,g,p.REB)])if b['kind']=='oreb'])),kinds))for ks in([(s,)for s in singles]if how=='single'else pairs)]
            print(name,how,c,'  '.join(f"{''.join(map(str,ks))}:{n}+{x}"for ks,(n,x)in res),'| two-look mean' if how!='single'else'| mean',*np.round(np.mean([v for ks,v in res if len(ks)<3],0),1))
