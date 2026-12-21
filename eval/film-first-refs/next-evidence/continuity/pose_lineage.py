"""Anonymous pose lineage using a short bidirectional motion check."""
from math import dist
from statistics import median
from scipy.optimize import linear_sum_assignment
import numpy as np

def middle(p,a,b):
    pts=[p[j][:2] for j in (a,b) if p[j][2]>=.3]
    if not pts:return None
    return tuple(map(lambda xy:sum(xy)/len(xy),zip(*pts)))

def bodies(row):
    out=[]
    for p in sorted(row,key=lambda p:-sum(p[j][2] for j in (0,1,2,7,8))):
        if p[0][2]<.3:continue
        shoulder=middle(p,1,2)
        hip=middle(p,7,8)
        head=tuple(p[0][:2])
        if not shoulder or not hip or hip[1]<=shoulder[1]+6:continue
        height=median([dist(head,hip)/.43,dist(shoulder,hip)/.30])
        if not 40<=height<=180:continue
        if any(dist(head,a)<12 and dist(hip,c)<15 for a,b,c,h,pose in out):continue
        out.append((head,shoulder,hip,height,p))
    return out

def cost(tr,t,body):
    last=next(reversed(tr))
    gap=abs(t-last)
    a=tr[last]
    delta=[dist(x,y) for x,y in zip(a[:3],body[:3])]
    return (median(delta)+.25*max(delta)+.08*abs(body[3]-a[3]))/(12+5*gap)+.08*(gap-1)

def links(views):
    tracks=[]
    index={}
    for f,obs in views:
        active=[k for k,tr in enumerate(tracks) if abs(f-next(reversed(tr)))<=4]
        match={}
        if active and obs:
            matrix=np.asarray([[cost(tracks[k],f,b) for b in obs] for k in active])
            ii,jj=linear_sum_assignment(np.where(matrix>1,1000,matrix))
            for i,j in zip(ii,jj):
                if matrix[i,j]<=1:match[j]=active[i]
        for j,b in enumerate(obs):
            if j not in match:
                match[j]=len(tracks)
                tracks.append({})
            tracks[match[j]][f]=b
            index[f,j]=match[j]
    return index

def build(views):
    # Only pair observations that stayed together in both passes.
    forward=links(views)
    reverse=links(reversed(views))
    out={}
    for f,obs in views:
        for j,b in enumerate(obs):
            k=(forward[f,j],reverse[f,j])
            out.setdefault(k,{})[f]=b
    return list(out.values())

def heads(tracks,linear=True,shift=0):
    output={}
    for k,tr in enumerate(tracks):
        if len(tr)<2:continue
        h=median(v[3]for v in tr.values())
        pts={f:(v[0][0]+shift,v[0][1],h) for f,v in tr.items()}
        if linear:
            for a,b in zip(tr,list(tr)[1:]):
                if b-a>4:continue
                for f in range(a+1,b):
                    pts[f]=tuple((x*(b-f)+y*(f-a))/(b-a) for x,y in zip(pts[a],pts[b]))
        output[k]=pts
    return output

if __name__=='__main__':
    def make(x):
        p=[[x,100,.8],[x-5,110,.7],[x+5,110,.7]]+[[0,0,0]]*4+[[x-4,142,.8],[x+4,142,.8]]+[[0,0,0]]*2
        return p
    row=bodies([make(10),make(11),make(43)])
    assert len(row)==2
    seq=build([(0,row),(2,list(reversed(row))),(8,row)])
    assert len(seq)==4 and heads(seq)[0][1][:2]==(10,100) and 1 not in heads(seq,False)[0]
    assert all(3 not in tr for tr in heads(seq).values())
    print('Duplicate, ordering, interpolation, break checks passed.')

def agree(a,b):
    if not a or not b or abs(a['frame']-b['frame'])>4:return False
    errors=[dist(x[:2],b['body'][f][:2]) for f,x in a['body'].items() if f in b['body']]
    return len(errors)>=2 and sum(errors)/len(errors)<=12
