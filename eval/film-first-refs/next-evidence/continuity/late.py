"""Post-rim observations and anchor direction. Reference-free."""
from pathlib import Path
import sys,json
from math import hypot
from collections import Counter
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from paths import rows,near,ball_path
from supported import escape
from net_check import evidence

def qualified(hits):
    if not hits or evidence(hits,0)['crossing_pairs']:return False
    seen=Counter(z[0] for z in hits)
    pts=[p for p in hits if seen[p[0]]==1]
    for f,x,y in pts:
        if abs(x)>.6 or not -.6<y<.18:continue
        prior=[v for v in pts if 1<=f-v[0]<=8]
        if len(prior)<3 or y-prior[0][2]<.4:continue
        if max(b[0]-a[0]for a,b in zip(prior,prior[1:]+[(f,x,y)]))>3:continue
        part=[h for h in hits if f-8<=h[0]<=f+15]
        if escape(dict(hits=part)):return True
    return False

def direction(d):
    m=d['meta']
    raw=[];frames={}
    for j,boxes in enumerate(d['rows']):
        f=m['start']+j
        raw.extend(near(m,f,boxes))
        frames[f]=[(s,(x+m['left'])/1.5,(y+m['top'])/1.5) for k,s,x,y,*_ in boxes if k==1 and s>=.3]
    eligible=[]
    for f,x,y in raw:
        if hypot(x,y)>1 or len(frames[f])!=1:continue
        prior=[p for p in raw if 1<=f-p[0]<=7]
        if len(prior)<2 or y-prior[0][2]<.25:continue
        if any(v[0]-u[0]>3 for u,v in zip(prior,prior[1:]+[(f,x,y)])):continue
        eligible.append((hypot(x,y),f))
    chain=[]
    if eligible:
        _,f=min(eligible)
        _,x,y=frames[f][0]
        # Total possible confidence after the anchor is bounded by 90.
        chain=ball_path([(f,[(100.,x,y)],[])]+[(j,frames[j],[])for j in frames if j>f])
        assert chain[0][0]==f
    return dict(escape=qualified(raw),reverse=qualified([(-f,x,y) for f,x,y in reversed(raw)]),path=chain)

def run(g,o):
    predictions=[direction(d)for d in rows(g,o)]
    initial=json.loads((P/f'{g}{o}-net.json').read_text())
    for p,b in zip(predictions,initial,strict=True):
        p['t']=b['t']
        p['new']='carom_hint' if b['new']=='unknown' and p['escape'] else b['new']
    (P/f'{g}{o}-late.json').write_text(json.dumps(predictions))
    print(g,o,Counter(x['new']for x in predictions),sum(bool(x['escape'])for x in predictions),sum(bool(x['reverse'])for x in predictions),sum(len(x['path'])>=6 for x in predictions))
    if g=='W':
        from assess_paths import reviews
        for t,expected in reviews():
            r=min(predictions,key=lambda v:abs(t-v['t']))
            if abs(t-r['t'])<=2:print(t,expected,r['new'],len(r['path']))
if __name__=='__main__':
    for arg in sys.argv[1:]:run(arg[0],int(arg[1:]))
