"""Group ball paths into tries, give each to a team by end of the court, and compare with the sheet."""
import json,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import count
RULE=dict(notshot=.3,make=.5,gap=1.6)

def total(z,half,ours_left_first=True,r=RULE):
    ev=[];mid=sum(half)/2
    for t,l,p in zip(z['ht'],z['left'],z['hp']):
        if half[0]<t<half[1] or p[2]>r['notshot']:continue
        if ev and t-ev[-1][1]<r['gap']:ev[-1][1]=t;ev[-1][3]=max(ev[-1][3],p[1])
        else:ev.append([t,t,l,p[1]])
    o=np.array([(e[2]==(e[0]<mid))==ours_left_first for e in ev]);m=np.array([e[3]>r['make'] for e in ev]);return [int(o.sum()),int((o&m).sum()),int((~o).sum()),int((~o&m).sum())]

def verdict(got,s):
    T,M=s['fg'][1]+s['ft'][1],s['fg'][0]+s['ft'][0];return f"tries {got[0]}/{T} {'ok' if abs(got[0]-T)<=.15*T else 'FAIL'}  makes {got[1]}/{M} {'ok' if abs(got[1]-M)<=3 else 'FAIL'}  | other team {got[2]} tries {got[3]} makes, {s['points'][1]} points"

if __name__=='__main__':
    import ends
    S=json.loads((HERE/'sheet.json').read_text());O=Path(sys.argv[1]);bad=n=0
    for ns in (.3,.4,.5):
        for g,f in ends.TUNE.items():
            with np.load(ends.ROOT/f/'proxy.npz') as q:h=count.halftime(q['people'],int(q['seconds']))
            z=np.load(O/f'{g}.npz');print(ns,g,verdict(total(z,h,r=dict(RULE,notshot=ns)),S[g]))
            if ns==.5:mm=z['y']<2;bad+=int(((z['p'].argmax(1)==1)!=(z['y']==1))[mm].sum());n+=int(mm.sum())
    print('held-out make or miss wrong',bad,'of',n)
