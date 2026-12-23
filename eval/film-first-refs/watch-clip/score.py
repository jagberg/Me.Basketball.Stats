"""Exp-246 scorer. App environment. usage: score.py K Q=answers.jsonl S=answers.jsonl"""
import json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'shot-evidence'))
import finder as F
k=int(sys.argv[1]);cred=F.runs.runs();tot={};S=[];Y=[]
for a in sys.argv[2:]:
    g,f=a.split('=');R=[json.loads(l)for l in Path(f).read_text().splitlines()];T=F.truth(g)
    t=np.array([r['t']-k/25 for r in R]);z=np.array([[r[c]for c in'ABC']for r in R]);s=z[:,0]-np.logaddexp(z[:,1],z[:,2])
    old=[q['t']for q in cred[g,k]if q['kind']in('fga','ft')];new=F.choose(t,s,0.)
    y=np.array([min(abs(x-u)for u in T)<=1. for x in t]);S+=list(s);Y+=list(y)
    print(g,len(R),'clips; letters',{c:int((z.argmax(1)==i).sum())for i,c in enumerate('ABC')},'other first token',sum(r['top'].strip()not in list('ABC')for r in R))
    for name,P in(('build',old),('model',new),('joined',old+[u for u in new if all(abs(u-v)>F.TOL for v in old)])):
        n,x,miss=F.grade(T,P);q=tot.setdefault(name,[0,0,0]);q[0]+=n;q[1]+=len(T);q[2]+=x;print(f'  {name:7}{n}/{len(T)} extra {x} missing {miss}')
S=np.array(S);Y=np.array(Y);p,n=S[Y],S[~Y]
print('ranking (chance a true shot outscores another moment)',round(float((p[:,None]>n[None]).mean()+.5*(p[:,None]==n[None]).mean()),3),len(p),'v',len(n))
print({a:f'{b[0]}/{b[1]} extra {b[2]}'for a,b in tot.items()})
