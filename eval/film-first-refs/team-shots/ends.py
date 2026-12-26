"""Which team attacks which end, and when they swap, from the shooters' shirts over the whole game."""
import json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
import ruzzty_identity
ROOT=Path.home()/'Movies/GloryLeague/Development/ruzzty'
TUNE={'2026-09-03':'research-20261222T015749Z-181de220ea','2026-09-17':'research-20261222T032256Z-dfe4f356ca',
      '2026-10-08':'run163-S','2026-10-22':'run136-Q'}

def load(folder):
    p=ROOT/folder
    events=json.loads((p/'proxy.hypotheses.json').read_text());net=json.loads((p/'proxy.net.json').read_text())
    with np.load(p/'proxy.npz') as z:people,crops,objects,n=z['people'],z['crops'],z['objects'],int(z['seconds'])
    light=np.concatenate([ruzzty_identity.measure(crops[j:j+500])[:,0] for j in range(0,len(crops),500)])
    return events,net,people,light,objects,n

def shirts(events,people,light):
    """White share of the torso nearest the ball while it rises, NaN when nobody is close."""
    out=[]
    for e in events:
        best=(9,np.nan)
        for t,x,y in e['rising'] or e['release']:
            for j in np.where(people[:,0]==round(t))[0]:
                u,v,w,h=people[j,2:6]
                d=np.hypot(u-x,v-.42*h-y)/h
                if d<min(best[0],1.2):best=(d,light[j])
        out.append(best[1])
    return np.array(out)

def fit(t,left,white,n):
    """Swap time and orientation that agree with most shirts. Swap is searched in the middle third."""
    ok=np.isfinite(white);best=None
    for s in range(n//3,2*n//3,10):
        a=(left==(t<s))[ok]                      # True where the shot is at 'end A'
        gap=np.mean(white[ok][a])-np.mean(white[ok][~a]) if 0<a.sum()<len(a) else 0
        if best is None or abs(gap)>abs(best[0]):best=(gap,s)
    gap,s=best
    return s,(left==(t<s))==(gap>0),gap

if __name__=='__main__':
    for g,f in TUNE.items():
        ev,net,people,light,o,n=load(f)
        t=np.array([e['t']for e in ev]);left=np.array([e['hoop'][0]<480 for e in ev]);w=shirts(ev,people,light)
        s,ours,gap=fit(t,left,w,n);m=np.array([bool(q['through_net'])for q in net])
        q=np.sort(t);k=(q[:-1]>n/3)&(q[1:]<2*n/3);i=np.argmax(np.where(k,np.diff(q),0))
        print(g,'swap',s,'longest quiet',q[i],q[i+1],'gap',round(gap,3),'shirts',np.isfinite(w).sum(),'median white ours/theirs',np.nanmedian(w[ours]).round(2),np.nanmedian(w[~ours]).round(2),'| ours',ours.sum(),m[ours].sum(),'theirs',(~ours).sum(),m[~ours].sum())
