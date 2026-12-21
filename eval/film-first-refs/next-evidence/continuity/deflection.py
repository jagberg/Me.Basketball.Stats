"""Rim-relative deflection hypothesis. Only direct, single-ball observations."""
from collections import Counter
from math import hypot

def reversals(observations):
    freq=Counter(h[0]for h in observations)
    pts=sorted(p for p in observations if freq[p[0]]==1)
    for f,x,y in pts:
        if abs(x)>.60 or not -.55<y<.12:continue
        before=[p for p in pts if 2<=f-p[0]<=7]
        after=[p for p in pts if 2<=p[0]-f<=7]
        if len(before)<2 or len(after)<2:continue
        a,u,v=before[0];b,m,n=after[-1]
        track=[p for p in pts if a<=p[0]<=b]
        if any(r-t>3 or hypot(s-i,z-j)>.75*(r-t) for (t,i,j),(r,s,z) in zip(track,track[1:])):continue
        if y-v<.24:continue
        side=(x-u)*(m-x)<0 and min(abs(x-u),abs(m-x))>=.32
        up=y-n>=.32
        if not (side or up):continue
        escape=[p for p in pts if 3<=p[0]-f<=12 and (abs(p[1])>1 or p[2]<-1)]
        if not escape:continue
        if any(abs(i)<.5 and .22<j<1.2 and 0<t-f<=12 for t,i,j in pts):continue
        yield f

def resolve(hits,old):
    if old!='unknown':return old
    if any(abs(x)<.5 and .23<y<1.1 for _,x,y in hits):return 'unknown'
    return 'carom_hint' if any(reversals(hits))else 'unknown'

if __name__=='__main__':
    arc=[(1,-1.2,-1),(3,-.7,-.6),(5,.05,-.25),(7,-.6,-.3),(9,-1.1,-.2)]
    assert resolve(arc,'unknown')=='carom_hint'
    assert resolve(arc+[(8,0,.55)],'unknown')=='unknown'
    assert resolve(arc[:3],'unknown')=='unknown'
    assert resolve(arc,'passage_hint')=='passage_hint'
