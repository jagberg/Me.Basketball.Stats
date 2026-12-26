"""Drop false tries, then judge make or miss. Each game is judged by a rule taught on the other three."""
import json,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import count,ends
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
L=json.loads((HERE/'labels.json').read_text());t={g:[q['t'] for q in v] for g,v in L.items()};S={g:[q['label'] for q in v] for g,v in L.items()}
G={}
def load(g):
    d=count.BASE/g;rows=np.load(d/'rows.npy');z=np.load(d/'ball.npz');b=z['blobs'];net=z['net'];f=rows[:,0]
    still=(abs(b[:,1]-.2)<.3)&(abs(b[:,2]-.05)<.16)&(b[:,3]*b[:,4]<.16);b=b[~still]
    vel=np.r_[0,abs(np.diff(rows[:,1]))/np.maximum(1,np.diff(f)/2)]
    return dict(ev=count.events(d),ft=f/25,b=b,bt=f[b[:,0].astype(int)]/25,net=net,scale=np.nanpercentile(net,75)-np.nanpercentile(net,25),vel=vel,score=rows[:,4])
def real(D,e):
    ks=[k for k in e['tracks'] if len(k)>=4];w=(D['ft']>e['t']-.3)&(D['ft']<e['t']+.3)
    return any(np.ptp(k[:,2])>=.45 and np.hypot(np.ptp(k[:,1]),np.ptp(k[:,2]))>=1.2 and .24<np.median(k[:,3])<.64 for k in ks) and np.median(D['vel'][w])<60
def feats(D,e):
    k=(D['bt']>e['t']-.3)&(D['bt']<e['end']+1);b=D['b'][k];t=D['bt'][k]
    best=np.array([1.5,1.5,1.,0,0,.0])
    top=np.where((abs(b[:,1])<.75)&(b[:,2]>-.75)&(b[:,2]<.15))[0];low=np.where((b[:,2]>.7)&(b[:,2]<1.7)&(abs(b[:,1])<1))[0]
    cost=9
    for i in top:
        for j in low:
            dt=t[j]-t[i]
            if not .1<dt<.75:continue
            m=(t>t[i])&(t<t[j])&(b[:,2]>.15)&(b[:,2]<.8);xm=abs(b[m,1]).min() if m.any() else (abs(b[i,1])+abs(b[j,1]))/2
            side=(m&(abs(b[:,1])>.7)).any()
            c=abs(b[i,1])+1.5*abs(b[j,1])+xm+.6*side
            if c<cost:
                w=(D['ft']>=t[i])&(D['ft']<=t[j]+.35);p=np.nanmax(np.r_[D['net'][w],0])/D['scale'];q=np.nanmean(np.r_[np.sort(D['net'][w])[-5:],0])/D['scale']
                cost=c;best=np.array([abs(b[i,1]),abs(b[j,1]),xm,dt/(b[j,2]-b[i,2]),np.log1p(max(p,0)),np.log1p(max(q,0))])
    return best,cost<9
for g in S:G[g]=load(g)
R=[];
for g,s in S.items():
    D=G[g]
    for a,l in zip(t[g],s):
        e=min(D['ev'],key=lambda e:abs(e['t']-a));x,ok=feats(D,e);R.append((g,a,l,real(D,e),ok,x))
print('real-shot filter:',{l:(sum(r[3] for r in R if r[2]==l),sum(r[2]==l for r in R)) for l in 'NXMU'},'lost',[(r[0],r[1],r[2]) for r in R if r[2] in'XM' and not r[3]],'kept N',[(r[0],r[1]) for r in R if r[2]=='N' and r[3]])
print('drop seen:',{l:(sum(r[4] for r in R if r[2]==l),sum(r[2]==l for r in R)) for l in 'NXMU'},[(r[0],r[1]) for r in R if r[2]=='M' and not r[4]])
use=[r for r in R if r[2] in 'XM' and r[4]]
def train(rs):return make_pipeline(StandardScaler(),LogisticRegression(C=1.)).fit([r[5] for r in rs],[r[2]=='M' for r in rs])
sheet=json.loads((HERE/'sheet.json').read_text());bad=[]
for g in S:
    m=train([r for r in use if r[0]!=g]);h=[r for r in use if r[0]==g];p=m.predict_proba([r[5] for r in h])[:,1]
    bad+=[(g,r[1],r[2],round(q,2)) for r,q in zip(h,p) if (q>.5)!=(r[2]=='M')]
    D=G[g]
    with np.load(ends.ROOT/ends.TUNE[g]/'proxy.npz') as z:s,e=count.halftime(z['people'],int(z['seconds']))
    ev=[q for q in D['ev'] if not s<q['t']<e and real(D,q)];mk=[]
    for q in ev:x,ok=feats(D,q);mk.append(ok and m.predict_proba([x])[0,1]>.5)
    ours=np.array([q['left']==(q['t']<(s+e)/2) for q in ev]);mk=np.array(mk);q=sheet[g]
    print(g,'tries',ours.sum(),'/',q['fg'][1]+q['ft'][1],'makes',(mk&ours).sum(),'/',q['fg'][0]+q['ft'][0],'| theirs',(~ours).sum(),(mk&~ours).sum(),'pts',q['points'][1])
print('held-out make/miss errors',len(bad),'of',sum(r[2] in 'XM' for r in R),bad)
