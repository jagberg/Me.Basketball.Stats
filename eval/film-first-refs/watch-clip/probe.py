"""Exp-247. Judge shot clips. Everything learned comes from the other three games only.
usage: probe.py K_TRAIN K_TEST   reads out/, prints ranking and joined counts"""
from pathlib import Path
import json,sys
import numpy as np
H=Path(__file__).resolve().parent
import combine as c
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler,Normalizer
F=c.F;NAME=dict(N='N{}-fga-ft-w',D='D{}-fga-ft-w',Q='Q{}-shot-w',S='S{}-shot-w');ASK=('abc','hold','leave')
def truth(g):return sorted((e['rim']or e['t'])if g in'ND'else e['t']for e in F.runs.fs.ev.rows(g)[0]['events']if e['kind']in('fga','ft')and not set(e.get('unclear',()))&{'happened','who'})
def load(g,k):
    f=[np.load(p)for p in sorted((H/'out'/NAME[g].format(k)).glob('*.npz'))];t=np.array([float(z['t'])for z in f])-k/25;T=np.array(truth(g))
    d=abs(t[:,None]-T[None]).min(1)
    return dict(t=t,y=d<=1,edge=(d>1)&(d<=2),m=np.array([[float(z['m_'+a])for a in ASK]for z in f]),h=np.array([np.concatenate([z['h_'+a]for a in ASK])for z in f],'f4'))
def rank(u,y):p,n=u[y],u[~y];return float((p[:,None]>n[None]).mean()+.5*(p[:,None]==n[None]).mean())
def joined(g,k,t,s,cut):
    old=[q['t']for q in c.cred[g,k]if q['kind']in('fga','ft')];new=F.choose(t,s,cut)
    return F.grade(truth(g),old+[u for u in new if all(abs(u-v)>F.TOL for v in old)])
def model(kind):
    lr=lambda C:LogisticRegression(C=C,max_iter=3000,class_weight='balanced')
    return make_pipeline(StandardScaler(),lr(.1))if kind=='answers'else make_pipeline(StandardScaler(),Normalizer(),lr(1.))
def fit(kind,tr):
    X=lambda d:d['m']if kind=='answers'else d['h'];keep=[~d['edge']for d in tr]
    m=model(kind).fit(np.vstack([X(d)[i]for d,i in zip(tr,keep)]),np.concatenate([d['y'][i]for d,i in zip(tr,keep)]));return lambda d:m.decision_function(X(d))
def scores(train,test):
    """Log odds from answers, from hidden states, and their mean, for the test game."""
    a,b=fit('answers',train),fit('hidden',train);return dict(shoot=test['m'][:,0],answers=a(test),hidden=b(test),both=(a(test)+b(test))/2)
def learned(kind,D,games,a):
    """Cut-off with the best joined F1 on the training games, each scored by a model that never saw it."""
    S={g:scores([D[o]for o in games if o!=g],D[g])[kind]for g in games};best=(-1,0)
    for q in np.unique(np.round(np.concatenate(list(S.values())),2)):
        r=[joined(g,a,D[g]['t'],S[g],q)for g in games];n=sum(x[0]for x in r);e=sum(x[1]for x in r);best=max(best,(2*n/(sum(len(truth(g))for g in games)+n+e),q))
    return best[1]
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]);G=list(sys.argv[3])if len(sys.argv)>3 else list('NDQS');D={g:load(g,a)for g in G};E=D if a==b else{g:load(g,b)for g in G}
    print({g:(len(E[g]['t']),int(E[g]['y'].sum()))for g in G});R={g:scores([D[o]for o in G if o!=g],E[g])for g in G}
    for i,n in enumerate(ASK):print(f'{n:8}',{g:round(rank(E[g]['m'][:,i],E[g]['y']),3)for g in G})
    for kind in('shoot','answers','hidden','both'):
        tot=[0,0,0];out=[]
        for g in G:
            cut=learned(kind,D,[o for o in G if o!=g],a)if len(G)>2 else 0;n,x,miss=joined(g,b,E[g]['t'],R[g][kind],cut);tot[0]+=n;tot[1]+=len(truth(g));tot[2]+=x
            out.append(f"{g} rank {rank(R[g][kind],E[g]['y']):.3f} cut {cut:.2f} {n}/{len(truth(g))} +{x}")
        print(f'{kind:8}',' | '.join(out),'| ALL',f'{tot[0]}/{tot[1]} extras {tot[2]}')
