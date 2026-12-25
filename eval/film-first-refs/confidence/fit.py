"""Held-out check of model.py. usage: fit.py 12 | 34 | 0 | save    Only this file and data.py read answers."""
import json,pickle,sys
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
H=Path(__file__).resolve().parent;F=H.parent;sys.path[:0]=[str(H),str(F),str(F/'watch-clip')]
from evidence import KINDS
import model as mo
arg=sys.argv[1];sys.argv=['x','0']
import ten as t
S=t.ev.scorer;D=pickle.loads((H/'out/data.pkl').read_bytes());T={g:t.truth(g,KINDS)for g in t.G};PAIR={1:2,2:1,3:4,4:3,0:1}
def hits(g,k,x,tol=None):return any(e['kind']==k and abs(e['t']-x)<=(tol or(3 if g in'SQ'and k in('fga','ft')else 1.5))for e in T[g])
def errors(a):
    P=D[a][0];g=a[1];ok=lambda p,e:p['kind']==e['kind']and abs(p['t']-e['t'])<=1.5 and all(p.get(f)is None or p[f]==e.get(f)for f in('made','value'))
    return[(e['t'],e['kind'])for e in T[g]if not any(ok(p,e)for p in P)]+[(p['t'],p['kind'])for p in P if p['kind']in KINDS and not hits(g,p['kind'],p['t'],1.5)]
def others(a,three=False):return[D[k,a[1]][0]for k in((1,2,3,4)if three else(PAIR[a[0]],))if k!=a[0]]
def fit(train,three=False):
    m=dict(w={},scale={k:1. for k in KINDS},bad={'both':{},'one':{}},extra={})
    for k in KINDS:
        X=[];Y=[]
        for a in train:
            for q,z,x in D[a][1]:
                if z==k:x=x.copy();x[mo.NC]=0;X.append(x);Y.append(hits(a[1],k,q))
        X=np.array(X);mu,sd=X.mean(0),X.std(0);sd[sd==0]=1;c=LogisticRegression(C=.05,max_iter=2000).fit((X-mu)/sd,Y);m['w'][k]=dict(w=c.coef_[0].tolist(),b=float(c.intercept_[0]),m=mu.tolist(),s=sd.tolist())
    rows={'both':[],'one':[],'extra':[]}
    for a in train:
        pool=mo.merge(others(a,three));P=[p for p in D[a][0]if p['kind']in KINDS]
        for p in P:rows['both'if mo.near(p,pool)else'one'].append((p['kind'],hits(a[1],p['kind'],p['t'],1.5)))
        rows['extra']+=[(p['kind'],hits(a[1],p['kind'],p['t'],1.5))for p in pool if not mo.near(p,P)]
    for w,R in rows.items():
        allr=(sum(y for _,y in R)+1)/(len(R)+2)
        for k in KINDS:
            y=[y for q,y in R if q==k];v=(sum(y)+4*allr)/(len(y)+4)
            if w=='extra':m['extra'][k]=v
            else:m['bad'][w][k]=1-v
    for k in KINDS:   # rescale to the number of plays really hidden
        got=want=0
        for a in train:
            ex={round(p['t'],2)for p in mo.merge(others(a,three))};lost=[q for q,e in errors(a)if e==k and hits(a[1],k,q,.01)and not any(abs(q-x)<=1.5 for x in ex)];want+=len(lost);got+=sum(c for q,z,c in mo.hidden(D[a][0],D[a][1],others(a,three),m)if z==k and round(q,2)not in ex)
        m['scale'][k]=(want+.5)/(got+.5)
    return m
def check(ks,fitk,three=False):
    N=(10,20,30,40);hit=dict.fromkeys(N,0);tot=0;rec=[];kind={};left=[]
    for g in t.G:
        train=[(k,h)for k in fitk for h in t.G if h!=g];m=fit(train,three);base=[S.score_game(t.ev.rows(h)[0],D[k,h][0],S.GAMES[h][3])for k,h in train]
        for k in ks:
            a=(k,g);r=mo.assess(D[a][0],D[a][1],others(a,three),m);E=errors(a);tot+=len(E);res=S.score_game(t.ev.rows(g)[0],D[a][0],S.GAMES[g][3])
            for n in N:
                c=mo.clips(r['doubts'],n);z=[any(abs(q-x)<=4 for x,_ in c)for q,_ in E];hit[n]+=sum(z)
                if n==30:
                    for(q,e),y in zip(E,z):v=kind.setdefault(e,[0,0]);v[0]+=y;v[1]+=1;left+=[]if y else[(k,g,e,round(q,1))]
            for s in mo.STAT:rec.append((g,s,r['stats'][s],res[s]['status'].startswith('correct'),(sum(b[s]['status'].startswith('correct')for b in base)+1)/(len(base)+2)))
    c,y,b=(np.array([r[i]for r in rec],float)for i in(2,3,4))
    print('THREE extra runs'if three else'ONE extra run','| mistakes inside the clips',{n:f'{v}/{tot} {v/max(tot,1):.0%}'for n,v in hit.items()},'| at 30 by kind',kind)
    if len(set(y))>1:print(f'  stats {len(y)}, right {y.mean():.0%} | ranking {roc_auc_score(y,c):.2f} (usual rate {roc_auc_score(y,b):.2f}) | squared error {((c-y)**2).mean():.3f} (usual rate {((b-y)**2).mean():.3f})')
    for lo,hi in((0,.2),(.2,.5),(.5,.8),(.8,1.01)):
        i=(c>=lo)&(c<hi);print(f'  said {lo:.0%} to {min(hi,1):.0%}:',f'{i.sum()} stats, right {y[i].mean():.0%}'if i.any()else'none')
    return rec,left
if __name__=='__main__':
    if arg=='save':(H/'model.json').write_text(json.dumps(dict(fitted_on='shifts 1 to 4 of four development games',maccabi_and_ruzzty=True,**fit([(k,g)for k in(1,2,3,4)for g in t.G],True)),indent=1)+'\n')
    else:
        ks=[int(c)for c in arg];rec,left=check(ks,(1,2)if arg=='12'else(1,2,3,4));print('  not reached at 30:',left)
        if arg!='12':check(ks,(1,2,3,4),True)
        if arg=='0':print('\n'.join(f'  {g} {s:7}{c:5.0%} {"right"if y else"WRONG"}'for g,s,c,y,_ in rec))
