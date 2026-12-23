"""Exp-262. usage: fuse262.py"""
import itertools,json,math,subprocess,sys
from pathlib import Path
import numpy as np
ARGS=sys.argv[1:];sys.argv=['x','3','4']
import pool2 as p2
for k in(1,2):p2.R[k]=p2.load(k)
import foul as fo
ph=fo.ph;t=ph.t;t.K='all';SH=[k for k in(2,3,4)if p2.R[k]['shot']]
sec=[]
for kf,af,off in(('out/second-key.json',['A','B'],0),('out/two-3-key.json',['3'],0),('out/two-4-key.json',['4'],0)):
    key=json.loads(Path(kf).read_text());d='second-answers'if'second'in kf else'two-answers';A=[{int(k):v for k,v in json.loads(Path(f'out/{d}/{a}.json').read_text()).items()}for a in af]
    sec+=[dict(g=r['game'],t=r['t'],s=np.mean([a[r['n']]['reb']for a in A]),side=A[0][r['n']]['side'])for r in key if r.get('type')!='control']
det=[]
for K in(3,4):
    A={}
    for f in Path(f'out/detail{K}-answers').glob('*.json'):A.update({int(a):b for a,b in json.loads(f.read_text()).items()})
    det+=[dict(A[r['n']],g=r['game'],t=r['t'])for r in json.loads(Path(f'out/detail-{K}-key.json').read_text())]
W263='w263'in ARGS
lg=lambda s:math.log((min(max(s,1),99))/(100-min(max(s,1),99)))
def cands(g,what):
    kinds=t.SHOT if what=='shot'else t.REB;L=[dict(p,k=k)for k in(1,2,3,4)for p in ph.R[k][g]if p['kind']in kinds];J=[dict(r,k=k)for k in(SH if what=='shot'else(3,4))for r in p2.R[k][what if what=='shot'else'reb']if r['g']==g]
    T=[(p['t'],0)for p in L]+[(r['t'],1-r['s']/1000)for r in J if r['s']>=30];out=[]
    for c,_ in sorted(T,key=lambda x:x[1]):
        if any(abs(c-o['t'])<=1.5 for o in out):continue
        v=[min((p for p in L if p['k']==k and abs(p['t']-c)<=1.5),key=lambda p:abs(p['t']-c),default=None)for k in(1,2,3,4)];v=[p for p in v if p]
        js=[max((r for r in J if r['k']==k and abs(r['t']-c)<=1.5),key=lambda r:r['s'],default=None)for k in(SH if what=='shot'else(3,4))];js=[r for r in js if r]
        s2=[r for r in sec if r['g']==g and abs(r['t']-c)<=1.5]if what=='reb'else[]
        sc=[r['s']for r in(s2 or js)];q=dict(t=c,n=len(v),j=float(np.mean([lg(s)for s in sc]))if sc else 0.)
        maj=lambda W:max(W,key=W.count)if W else None
        if what=='reb':
            sd=[p['kind']for p in v]or[{'off':'oreb','def':'dreb'}.get(r['side'])for r in(s2 or js)];sd=[x for x in sd if x]
            if not sd:continue
            q['kind']=maj(sd)
        else:
            ft=[bool(r['ft'])for r in js if r['s']>=50];dd=[r for r in det if r['g']==g and abs(r['t']-c)<=1.5];q['kind']=('ft'if maj(ft)else'fga')if ft else maj([p['kind']for p in v])
            m=[p['made']for p in v if p.get('made')is not None];q['made']=maj(m)if m and not W263 else((2*sum(m)-len(m)+(.5*np.mean([lg(r['made'])for r in dd])if dd else 0))>0 if m or dd else None);q['made']=None if q['made']is None else bool(q['made'])
            w=[p['value']for p in v if p.get('value')]if q['kind']=='fga'else[];w=w or[int(r['kind'])for r in dd if str(r['kind'])in'23'];q['value']=maj(w)if q['kind']=='fga'else None
        out.append(q)
    return out
C={(g,w):cands(g,w)for g in t.G for w in('shot','reb')};GRID=list(itertools.product((.5,1,2,3),(0,.5,1),(.5,1.5,2.5,3.5)))
def take(g,w,th):return[c for c in C[g,w]if th[0]*c['n']+th[1]*c['j']>th[2]]
def wrong(g,w,th):
    P=take(g,w,th)if w=='reb'else fo.foul(take(g,w,th)+[dict(c)for c in take(g,'reb',th)if c['kind']=='oreb']);kinds=t.REB if w=='reb'else t.SHOT;P=[p for p in P if p['kind']in kinds];T=t.truth(g,kinds);h=sum(1 for e in T if(q:=t.near(e['t'],P,kinds))and q['kind']==e['kind']);return len(T)+len(P)-2*h
def best(games,w):return min(GRID,key=lambda th:(sum(wrong(g,w,th)for g in games),abs(th[0]-1),th[1]))
def full(g,ts,tr):
    B=take(g,'reb',tr);S=[p for p in fo.foul(take(g,'shot',ts)+[b for b in B if b['kind']=='oreb'])if p['kind']in t.SHOT];return[p for p in ph.pool((1,2,3,4),g,1)if p['kind']not in t.SHOT+t.REB]+S+B
if __name__=='__main__':
    pick={g:[best([x for x in t.G if x!=g],w)for w in('shot','reb')]for g in t.G};print(pick);R=t.score('rotated',lambda g:full(g,*pick[g]));al=[best(t.G,w)for w in('shot','reb')];print(al);t.score('chosen on all four (not a test)',lambda g:full(g,*al))
    for g in t.G:
        P=full(g,*pick[g]);T=[dict(e,t=t.when(g,e))for e in t.ev.rows(g)[0]['events']];fam=lambda k:t.SHOT if k in t.SHOT else(k,);m=lambda x:f"{int(x['t']//60)}:{x['t']%60:05.2f}"
        print(g,'missed',[(e['kind'],m(e))for e in T if not t.near(e['t'],P,fam(e['kind']))],'extra',[(p['kind'],m(p),p.get('n'),round(p.get('j',0),1))for p in P if not t.near(p['t'],T,fam(p['kind']))],'wrong',[(m(e),(e['kind'],e.get('value'),e['made']),(q['kind'],q.get('value'),q['made']))for e in T if e['kind']in t.SHOT and(q:=t.near(e['t'],P,t.SHOT))and(q['kind'],q['made'],q.get('value')if q['kind']=='fga'else None)!=(e['kind'],e['made'],e.get('value')if e['kind']=='fga'else None)])
