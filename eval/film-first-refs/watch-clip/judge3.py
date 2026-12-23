"""k = 1 choices only: does adding ball measurements help, and how strong should each learner be?"""
import json,sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import judge2 as q,ballcue as bc
j,p,G=q.j,q.p,q.G
def load(g,k):
    d=q.load(g,k,scale=False);n=p.NAME[g].format(k);z=j.read(n+'-5')if (p.H/'out'/(n+'-5')).exists()else j.read(n);T=np.array([float(v['t'])for v in z.values()])-k/25;I=list(z)
    ids=[I[int(abs(T-t).argmin())]for t in d['t']];C=bc.maccabi(g,k,ids)if g in'ND'else bc.ruzzty(g,k,{i:float(z[i]['t'])for i in ids})
    d['b']=np.array([C[i]for i in ids]);return d
def fit(tr,te,ball,ca,ch,wh):
    y=np.concatenate([d['y'][~d['edge']]for d in tr]);lr=lambda C:j.LogisticRegression(C=C,max_iter=4000,class_weight='balanced');X=lambda d:np.hstack([d['m'],d['b']])if ball else d['m']
    s=j.make_pipeline(j.StandardScaler(),lr(ca)).fit(np.vstack([X(d)[~d['edge']]for d in tr]),y).decision_function(X(te))
    if wh:s=s+wh*sum(j.make_pipeline(j.StandardScaler(),j.Normalizer(),lr(ch)).fit(np.vstack([d['h'][i][~d['edge']]for d in tr]),y).decision_function(te['h'][i])for i in range(3))/3
    return s
def total(D,E,k,o):
    out=[];tot=[0,0]
    for g in G:
        tr=[x for x in G if x!=g];S={x:fit([D[z]for z in tr if z!=x],D[x],*o)for x in tr};N=sum(len(p.truth(x))for x in tr);best=(-1,0)
        for c in np.unique(np.round(np.concatenate(list(S.values())),1)):
            r=[j.join(x,1,D[x],S[x],c)for x in tr];n=sum(v[0]for v in r);e=sum(v[1]for v in r);best=max(best,(2*n/(N+n+e),c))
        s=fit([D[x]for x in tr],E[g],*o);n,x,_=j.join(g,k,E[g],s,best[1]);tot=[tot[0]+n,tot[1]+x];out.append(f"{g} {p.rank(s,E[g]['y']):.2f} {n}+{x}")
    return o,tot,' | '.join(out)
if __name__=='__main__':
    D={g:load(g,1)for g in G};O=[(b,ca,ch,wh)for b in(0,1)for ca in(.03,.3)for ch,wh in((1,0),(.1,1),(1,1),(1,2))]
    with ProcessPoolExecutor(5,mp_context=__import__('multiprocessing').get_context('fork'))as ex:
        for r in ex.map(total,*zip(*[(D,D,1,o)for o in O])):print('ball' if r[0][0]else'    ',r[0][1:],r[1],r[2])
