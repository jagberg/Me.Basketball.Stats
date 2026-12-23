"""Exp-256. Two looks: average the judge over two film versions, take app credits from either. usage: pool2.py A B   (saved answers only)
Boards need judge answers at 1, 3, 4; shots at 2, 3, 4. Prints single looks, then the pair."""
import json,subprocess,sys
from pathlib import Path
import numpy as np
A,B=int(sys.argv[1]),int(sys.argv[2])
code='''
import sys,json;k=%d;sys.argv=['x',str(max(k,2))]
import join251 as j,ten as t
from pathlib import Path
t.K=k;C=j.p.c.cred
if k==1:
    j.runs.ALLOWED=(1,);reb=[dict(r,**j.answers(j.O/'cloudboard-answers')[r['n']])for r in json.loads((j.O/'cloudboard-key.json').read_text())]
else:reb=j.reb
sh=[]if k==1 else[dict(t=r['t'],s=r['shot'],ft=bool(r.get('ft')),g=r['game'])for r in j.new+j.own]
print(json.dumps(dict(app={g:t.app(g)for g in t.G},reb=[dict(t=r['t'],s=r['reb'],side=r['side'],g=r['game'])for r in reb],shot=sh,truth={g:t.truth(g,t.SHOT+t.REB)for g in t.G})))'''
def load(k):
    r=subprocess.run([sys.executable,'-B','-c',code%k],capture_output=True,text=True);assert not r.returncode,r.stderr[-900:];return json.loads(r.stdout.splitlines()[-1])
R={k:load(k)for k in{A,B}};SHOT=('fga','ft');REB=('oreb','dreb')
def pooled(ks,g,what,app_kinds,tol=1.5):
    """[(t, mean score, best row)] for judged moments, one per 1.5 s; a version with no sheet nearby counts 0."""
    J=sorted([r for k in ks for r in R[k][what]if r['g']==g],key=lambda r:-r['s']);out=[]
    for r in J:
        if any(abs(r['t']-o[0])<=tol for o in out):continue
        v=[max((q['s']for q in R[k][what]if q['g']==g and abs(q['t']-r['t'])<=tol),default=0)for k in ks];out.append((r['t'],float(np.mean(v)),r))
    return out
def union(ks,g,kinds,tol=1.5):
    P=[]
    for k in ks:
        for p in R[k]['app'][g]:
            if p['kind']in kinds and all(abs(p['t']-q['t'])>tol for q in P):P.append(p)
    return P
def boards(ks,g,cut):
    P=union(ks,g,REB)
    for t,s,r in pooled(ks,g,'reb',REB):
        if s>=cut and r['side']in('off','def')and all(abs(t-q['t'])>1.5 for q in P):P.append(dict(t=t,kind='oreb'if r['side']=='off'else'dreb'))
    return P
def shots(ks,g,cut,back=()):
    J=pooled(ks,g,'shot',SHOT);M=[]
    for p in union(ks,g,SHOT):
        n=min(J,key=lambda q:abs(q[0]-p['t']),default=None);n=n if n and abs(n[0]-p['t'])<=1.5 else None
        if n and max(q['s']for k in ks for q in R[k]['shot']if q['g']==g and abs(q['t']-p['t'])<=1.5)<20:continue
        M.append(dict(p,kind=('ft'if n[2]['ft']else'fga')if n and n[2]['s']>=50 else p['kind'],src='build'))
    for t,s,r in sorted(J,key=lambda q:-q[1]):
        if s>=cut and all(abs(t-q['t'])>1.5 for q in M):M.append(dict(t=t,kind='ft'if r['ft']else'fga',made=None,value=None,src='judge'))
    M.sort(key=lambda p:p['t']);ft=[p['t']for p in M if p['kind']=='ft']
    for t0 in[t for t in ft if not any(0<t-o<25 for o in ft)]:
        w=[m for m in M if m['kind']=='fga'and 8<t0-m['t']<40]
        if w and not any(0<b-w[-1]['t']<6 for b in back):M.remove(w[-1])
    return M
def grade(T,P,side):
    free=list(P);n=0;miss=[]
    for t in sorted(T,key=lambda x:x['t']):
        c=[p for p in free if abs(p['t']-t['t'])<=1.5]
        if c:q=min(c,key=lambda p:abs(p['t']-t['t']));free.remove(q);n+=(q['kind']==t['kind'])
        else:miss.append(round(t['t'],1))
    return n,len(T),len(free),miss,[round(p['t'],1)for p in free]
if __name__=='__main__':
    for ks in((A,),(B,),(A,B)):
        for cut in(70,80,90):
            r={g:grade([t for t in R[A]['truth'][g]if t['kind']in REB],boards(ks,g,cut),1)for g in'NDSQ'};print('boards',ks,cut,f"{sum(v[0]for v in r.values())}/{sum(v[1]for v in r.values())} +{sum(v[2]for v in r.values())}",{g:f'{v[0]}/{v[1]}+{v[2]}'for g,v in r.items()})if all(R[k]['reb']for k in ks)else None
        for cut in(70,80,90,95):
            if not all(R[k]['shot']for k in ks):continue
            r={g:grade([t for t in R[A]['truth'][g]if t['kind']in SHOT],shots(ks,g,cut,[b['t']for b in boards(ks,g,80)if b['kind']=='oreb']),0)for g in'NDSQ'};print('shots ',ks,cut,f"{sum(v[0]for v in r.values())}/{sum(v[1]for v in r.values())} +{sum(v[2]for v in r.values())}",{g:f'{v[0]}/{v[1]}+{v[2]}'for g,v in r.items()},'miss',{g:v[3]for g,v in r.items()if v[3]},'extra',{g:v[4]for g,v in r.items()if v[4]})
