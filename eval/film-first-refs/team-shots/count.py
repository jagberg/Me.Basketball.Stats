"""Turn ball positions into tries and makes, and give each to a team by end of the court."""
import json,sys
from pathlib import Path
import numpy as np
BASE=Path.home()/'Movies/GloryLeague/Development/ruzzty/rim-watch'
P=dict(above=-.05,near=1.25,travel=.5,gap=1.6,net=9.,drop=.35)

def tracks(b,frame):
    """Link positions whose step fits a flying ball. b: picture, dx, dy, w, h, fill, contrast."""
    still=(abs(b[:,1]-.2)<.3)&(abs(b[:,2]-.05)<.16)&(b[:,3]*b[:,4]<.16)      # the orange rim itself
    b=b[~still];live=[];done=[]
    for r in b:
        f=frame[int(r[0])];best=None
        for k in live:
            q=k[-1];dt=(f-q[0])/2
            if not 1<=dt<=6:continue
            v=(np.array(k[-1][1:3])-k[-2][1:3])/((k[-1][0]-k[-2][0])/2) if len(k)>1 else np.zeros(2)
            err=np.hypot(*(r[1:3]-(np.array(q[1:3])+v*min(dt,2))))
            lim=.75 if len(k)>1 else .95
            if err<lim*(1+.25*(dt-1)) and (best is None or err<best[0]):best=(err,k)
        if best:best[1].append((f,r[1],r[2],r[3]))
        else:live.append([(f,r[1],r[2],r[3])])
        done+=[k for k in live if f-k[-1][0]>12];live=[k for k in live if f-k[-1][0]<=12]
    return [np.array(k,float) for k in done+live if len(k)>=3]

def events(folder,p=P):
    rows=np.load(folder/'rows.npy')
    with np.load(folder/'ball.npz') as z:b,net=z['blobs'],z['net']
    frame=rows[:,0].astype(int);at={f:i for i,f in enumerate(frame)};hits=[]
    for k in tracks(b,frame):
        f,x,y=k[:,0],k[:,1],k[:,2]
        top=(y<p['above'])&(abs(x)<2.2)
        if not top.any() or np.hypot(np.ptp(x),np.ptp(y))<p['travel']:continue
        d=np.hypot(x,y+.15);j=int(np.argmin(d))
        if d[j]>p['near']:continue
        hits.append((f[j]/25,k))
    out=[]
    for t,k in sorted(hits,key=lambda q:q[0]):
        if out and t-out[-1]['end']<p['gap']:out[-1]['tracks'].append(k);out[-1]['end']=max(out[-1]['end'],k[-1,0]/25)
        else:out.append(dict(t=t,end=k[-1,0]/25,tracks=[k]))
    blobs=b[(abs(b[:,1])<.5)&(b[:,2]>p['drop'])&(b[:,2]<1.25)];bt=frame[blobs[:,0].astype(int)]/25 if len(blobs) else np.zeros(0)
    for e in out:
        i=at[int(e['tracks'][0][0,0])];e['left']=bool(rows[i,1]<960);made=False
        lo,hi=e['t']-.2,e['end']+.7
        pts=np.concatenate(e['tracks']);up=pts[(abs(pts[:,1])<.65)&(pts[:,2]<.1)]
        for q in bt[(bt>lo)&(bt<hi)]:
            if ((up[:,0]/25<q)&(up[:,0]/25>q-.5)).any():
                w=(frame/25>=q-.05)&(frame/25<=q+.45)
                if np.nanmax(np.r_[net[w],-9])>p['net']:made=True
        e['made']=made
    return out

def halftime(people,n,w=90):
    c=np.bincount(people[:,0].astype(int),minlength=n)[:n].astype(float);m=np.convolve(c,np.ones(w)/w,'valid');a,b=int(n*.38),int(n*.62)-w
    s=a+int(np.argmin(m[a:b]));return s,s+w

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).parent));import ends
    sheet=json.loads((Path(__file__).parent/'sheet.json').read_text())
    for g,f in ends.TUNE.items():
        with np.load(ends.ROOT/f/'proxy.npz') as z:s,e=halftime(z['people'],int(z['seconds']))
        ev=[q for q in events(BASE/g) if not s<q['t']<e];q=sheet[g]
        A=[x for x in ev if x['left']==(x['t']<(s+e)/2)];B=[x for x in ev if x not in A]
        print(g,'ours tries',len(A),'sheet',q['fg'][1]+q['ft'][1],'makes',sum(x['made']for x in A),'sheet',q['fg'][0]+q['ft'][0],'| theirs',len(B),'makes',sum(x['made']for x in B),'points',q['points'][1])
        if f.startswith('run'):
            K=[k for k in json.loads((ends.ROOT/f/'analysis.json').read_text())['events'] if k.get('type')in('FG','FT')]
            for k in K:
                m=[x for x in ev if -.3<x['t']-k['t']<3.2]
                if not m or any(x['made'] for x in m)!=bool(k['made']):print('   known',round(k['t'],1),k['type'],k['made'],[(round(x['t'],1),x['made']) for x in m])
