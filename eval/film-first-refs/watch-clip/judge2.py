"""Exp-247 judge, second form. As judge.py, plus three label-free steps:
each game's answers and hidden states are put on that game's own scale; the foul rule drops only the last
possible shot before his free throws; nothing in the first 8 s of film counts (camera starts before the tip-off).
usage: judge2.py K_TRAIN K_TEST"""
import sys
import numpy as np
import judge as j
p=j.p;G='NDQS'
def load(g,k,scale=True,foul='last',start=8):
    d=j.load(g,k);t=d['t'];ft=sorted(q['t']for q in p.c.cred[g,k]if q['kind']=='ft');shots=sorted(list(t)+[q['t']for q in p.c.cred[g,k]if q['kind']=='fga'])
    if foul=='last':
        firsts=[f for f in ft if not any(0<f-o<25 for o in ft)];last=[max((x for x in shots if 8<f-x<40),default=None)for f in firsts]
        d['foul']=np.array([any(l is not None and abs(x-l)<1.5 for l in last)for x in t])
    if foul is None:d['foul'][:]=False
    d['foul']|=t<start;d['raw']=d['m'][:,0].copy()
    if scale:z=lambda x:(x-x.mean(0))/(x.std(0)+1e-6);d['m']=z(d['m']);d['h']=[z(x)for x in d['h']]
    return d
def run(a,b,kinds=('shoot','sum','answers','hidden','both'),show=True,**o):
    D={g:load(g,a,**o)for g in G};E=D if a==b else{g:load(g,b,**o)for g in G};R={}
    for kind in kinds:
        tot=[0,0,0];out=[]
        for g in G:
            tr=[x for x in G if x!=g];s=j.fit([D[x]for x in tr],E[g])[kind];n,x,_=j.join(g,b,E[g],s,j.cut(kind,D,tr,a));T=len(p.truth(g));tot=[tot[0]+n,tot[1]+T,tot[2]+x];out.append(f"{g} {p.rank(s,E[g]['y']):.2f} {n}/{T}+{x}")
        R[kind]=tot
        if show:print(f'  {kind:8}',' | '.join(out),'| ALL',f'{tot[0]}/{tot[1]} extras {tot[2]}')
    return R
if __name__=='__main__':
    a,b=map(int,sys.argv[1:3])
    if a==b:
        for o in(dict(scale=False,foul='any',start=0),dict(scale=True,foul='any',start=0),dict(scale=False),dict(scale=True)):print(o);j_=run(a,b,**o)
    else:run(a,b)
