"""Exp-260 look-ahead. App-only credits pooled over frame phases, saved runs. usage: phase.py"""
import itertools,json,subprocess,sys
code='''
import sys,json;k=%d;sys.argv=['x',str(k if k in(0,2,3,4)else 2)]
import join251 as j
import ten as t
t.K=k
try:j.runs.ALLOWED=(k,)
except Exception:pass
print(json.dumps({g:t.app(g)for g in t.G}))'''
P={k:subprocess.Popen([sys.executable,'-B','-c',code%k],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)for k in range(5)};R={}
for k,p in P.items():
    o,e=p.communicate();assert not p.returncode,(k,e[-600:]);R[k]=json.loads(o.splitlines()[-1])
sys.argv=['x','0']
import ten as t
def pool(ks,g,need,tol=1.5):
    fam=lambda p:'shot'if p['kind']in t.SHOT else'reb'if p['kind']in t.REB else p['kind']
    L=sorted([dict(p,k=k)for k in ks for p in R[k][g]],key=lambda p:p['t']);C=[]
    for p in L:
        c=next((c for c in C if fam(c[0])==fam(p)and abs(c[0]['t']-p['t'])<=tol and p['k']not in{q['k']for q in c}),None)
        c.append(p)if c else C.append([p])
    out=[]
    for c in C:
        if len(c)<need:continue
        def mode(f):
            v=[p.get(f)for p in c if p.get(f)is not None];return max(v,key=v.count)if v else None
        kind=mode('kind');v=[p for p in c if p['kind']==kind];q=dict(v[0])
        for f in('made','value'):
            w=[p.get(f)for p in v if p.get(f)is not None]
            if f in q:q[f]=max(w,key=w.count)if w else None
        q.pop('k',None);out.append(q)
    return out
if __name__=='__main__':
    for k in range(5):t.K=k;t.score(f'app alone, phase {k}',lambda g:R[k][g])
    t.K='-'
    for n in(2,3,4):
        for ks in itertools.combinations((1,2,3,4),n):
            for need in range(1,n):t.score(f'phases {ks} need {need}',lambda g:pool(ks,g,need))
