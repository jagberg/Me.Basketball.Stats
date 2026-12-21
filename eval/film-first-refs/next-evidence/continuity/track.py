"""Pre-label solve of body trajectories and first visible gather."""
import json,sys
from pathlib import Path
from math import dist
from time import monotonic
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import replay as r
from pose_lineage import bodies,build,heads,agree
from events.first_control_v2 import first_control

def solve(ball,tracks,c,linear=True,shift=0):
    coords=heads(tracks,linear,shift)
    z=first_control(ball,coords)
    if not z or not c<z['frame']<=c+40:return None
    k=z['track']
    a,b=z['frame'],z['last']
    tr=tracks[k]
    onset={f:[*pt,f in tr] for f,pt in coords[k].items() if a<=f<=b}
    near=rivals=observed=0
    for f,x,y in ball:
        if not a<=f<=b:continue
        def touch(track):
            return f in track and any(p>=.3 and dist((wx+shift,wy),(x,y))<=.18*coords[k][f][2] for wx,wy,p in track[f][4][5:7])
        if f not in tr:continue
        observed+=1
        near+=int(touch(tr))
        rivals+=int(any(touch(other)for j,other in enumerate(tracks) if j!=k))
    return dict(frame=a,last=b,body=onset,near=near,rivals=rivals,observed=observed,samples=z['samples'])

def process(q,raw):
    w=q['window']
    c=round(w['contact']*25)
    ball=[(w['start']+j,*hits[0][1:])for j,hits in enumerate(q['query']['short']) if hits and w['start']+j>=c]
    obs=[(w['start']+j,bodies(row)) for j,row in enumerate(raw) if -5<=w['start']+j-c<=54]
    seq=build(obs)
    out=dict(full=solve(ball,seq,c),direct=solve(ball,seq,c,False),
             left=solve(ball,seq,c,shift=-60),right=solve(ball,seq,c,shift=60))
    for phase,key in enumerate(('even','odd')):
        out[key]=solve(ball,build([(f,v) for f,v in obs if (f-c)%2==phase]),c)
    return out

def run(mode):
    rows=[]
    t=monotonic()
    for g,i,q,role,points in r.stream():
        b=r.solve(q,role,{})
        trial=process(q,r.observations(mode,g,i,q))
        a=trial['full']
        row=dict(g=g,window=q['window'],base=b,sparse=b or r.solve(q,role,points),**trial)
        row['fallback']=b or a
        row['stable']=a if agree(a,row['even']) and agree(a,row['odd']) else None
        row['hands']=a if a and a['near']>=2 and not a['rivals'] else None
        row['stable_fallback']=b or row['stable']
        row['hand_fallback']=b or row['hands']
        rows.append(row)
    assert len(rows)==227
    (P/('track-'+mode+'.json')).write_text(json.dumps(rows,separators=(',',':')))
    print(mode,len(rows),round(monotonic()-t,2))

if __name__=='__main__':
    for mode in sys.argv[1:]:run(mode)
