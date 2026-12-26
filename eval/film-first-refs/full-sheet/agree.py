"""How far do two play-by-plays of the same stretch agree? agree.py START END A.jsonl B.jsonl. A is taken as the reference."""
import json,sys
from pathlib import Path
K={'shot':('who','value','made','assist'),'ft':('who','made'),'rebound':('who','kind'),'turnover':('who',),'steal':('who',),'block':('who',)}
def load(f,a,b):return [e for e in map(json.loads,filter(str.strip,Path(f).read_text().splitlines())) if a<=e['t']<b]
def match(A,B,reach=2.5):
    out=[];used=set()
    for x in A:
        c=[(abs(x['t']-y['t']),i) for i,y in enumerate(B) if i not in used and y['team']==x['team'] and y['type']==x['type'] and abs(x['t']-y['t'])<=reach]
        if c:i=min(c)[1];used.add(i);out.append((x,B[i]))
        else:out.append((x,None))
    return out,[y for i,y in enumerate(B) if i not in used]
if __name__=='__main__':
    a,b=map(float,sys.argv[1:3]);A,B=load(sys.argv[3],a,b),load(sys.argv[4],a,b)
    for team in 'WM':
        for k,F in K.items():
            m,x=match([e for e in A if e['team']==team and e['type']==k],[e for e in B if e['team']==team and e['type']==k]);h=[(p,q) for p,q in m if q]
            if m or x:print(team,k,f'{len(h)}/{len(m)} found, {len(x)} extra;',' '.join(f"{f} {sum(p.get(f)==q.get(f) for p,q in h)}/{len(h)}" for f in F))
