"""Exp-247 judge. One score per possible shot; every weight and cut-off is learned on the other games only.
usage: judge.py K_TRAIN K_TEST [GAMES]"""
import json,sys
from pathlib import Path
import numpy as np
import probe as p
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler,Normalizer
F=p.F;ANS=('abc','hold','leave','sleeves','pads');HID=('abc','leave','sleeves')
def read(d):return {int(f.stem):np.load(f)for f in(p.H/'out'/d).glob('*.npz')}
def load(g,k):
    n=p.NAME[g].format(k);five=(p.H/'out'/(n+'-5')).exists();A=read(n+'-5')if five else read(n);B=A if five else read(n+'-check');W=read(n+'-who');ids=sorted(i for i in A if i in B)
    pick=lambda i,q:(B if q=='sleeves'else A)[i]
    m=np.array([[float(pick(i,q)['m_'+q])for q in ANS[:4]]+[float(W[i]['m_pads'])if i in W else np.nan]for i in ids]);m[np.isnan(m)]=np.nanmedian(m[:,4])
    h=[np.array([pick(i,q)['h_'+q]for i in ids],'f4')for q in HID];t=np.array([float(A[i]['t'])for i in ids])-k/25;T=np.array(p.truth(g));d=abs(t[:,None]-T).min(1)
    keep=m[:,0]>0;ft=sorted(q['t']for q in p.c.cred[g,k]if q['kind']=='ft')
    foul=np.array([any(8<f-x<40 for f in ft)and not any(abs(f-x)<2 for f in ft)for x in t])     # fouled shot: his own free throws follow
    z=dict(t=t,y=d<=1,edge=(d>1)&(d<=2),m=m,foul=foul);z={a:b[keep]for a,b in z.items()};z['h']=[x[keep]for x in h];z['all']=int(len(keep));return z
def hid(x):return x/np.linalg.norm(x,axis=1,keepdims=True)
def fit(tr,te):
    y=np.concatenate([d['y'][~d['edge']]for d in tr]);lr=lambda C:LogisticRegression(C=C,max_iter=4000,class_weight='balanced')
    a=make_pipeline(StandardScaler(),lr(.1)).fit(np.vstack([d['m'][~d['edge']]for d in tr]),y).decision_function(te['m']);b=0
    for q in range(len(HID)):b=b+make_pipeline(StandardScaler(),Normalizer(),lr(1.)).fit(np.vstack([d['h'][q][~d['edge']]for d in tr]),y).decision_function(te['h'][q])/len(HID)
    return dict(shoot=te['m'][:,0],sum=te['m'][:,[0,2,3]].sum(1),answers=a,hidden=b,both=a+b)
def join(g,k,d,s,cut,foul=True):
    s=np.where(d['foul'],-99,s)if foul else s;return p.joined(g,k,d['t'],s,cut)
def cut(kind,D,G,k):
    S={g:fit([D[o]for o in G if o!=g],D[g])[kind]for g in G};N=sum(len(p.truth(g))for g in G);best=(-1,0)
    for q in np.unique(np.round(np.concatenate(list(S.values())),2)):
        r=[join(g,k,D[g],S[g],q)for g in G];n=sum(x[0]for x in r);e=sum(x[1]for x in r);best=max(best,(2*n/(N+n+e),q))
    return best[1]
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]);G=sys.argv[3]if len(sys.argv)>3 else'NDQS';D={g:load(g,a)for g in G};E=D if a==b else{g:load(g,b)for g in G}
    print({g:(E[g]['all'],len(E[g]['t']),int(E[g]['y'].sum()),'fouled',int(E[g]['foul'].sum()))for g in G});print({q:[round(p.rank(E[g]['m'][:,i],E[g]['y']),2)for g in G]for i,q in enumerate(ANS)})
    for kind in('shoot','sum','answers','hidden','both'):
        tot=[0,0,0];out=[];top=[0,0]
        for g in G:
            o=[x for x in G if x!=g];s=fit([D[x]for x in o],E[g])[kind];q=cut(kind,D,o,a)if len(o)>1 else 0;n,x,miss=join(g,b,E[g],s,q);T=len(p.truth(g));tot=[tot[0]+n,tot[1]+T,tot[2]+x]
            oc=max((join(g,b,E[g],s,v)[:2]for v in np.unique(s)),key=lambda r:2*r[0]/(T+sum(r)));top=[top[0]+oc[0],top[1]+oc[1]];out.append(f"{g} {p.rank(s,E[g]['y']):.2f} {n}/{T}+{x} (ceiling {oc[0]}+{oc[1]})")
        print(f'{kind:8}',' | '.join(out),'| ALL',f'{tot[0]}/{tot[1]} extras {tot[2]}, ceiling {top[0]} extras {top[1]}')
