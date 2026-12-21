"""Reuse number-route linkage on saved detector streams. No labels or event references."""
import sys,json,runpy,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
APP=P.parents[3]
sys.path[:0]=[str(APP),str(P.parents[1]/'route-720'),str(P)]
import number_identity as route
import ruzzty_link as link
import cv2 as cv
cv.setNumThreads(1)
sensor=runpy.run_path(str(P/'extract.py'))
RU=sensor['RU']

def base(k):
    return RU/sensor['games'][k][1]/'proxy.npz'

def scene(k):
    dest=P/f'scene-{k}.npz'
    if dest.exists():return
    src=base(k)
    movie=src.with_suffix('.mp4')
    line=route.identity.sideline(movie)
    if line is None:raise ValueError('Unregistered sideline')
    with np.load(src) as d:
        b,crops=d['people'],d['crops']
        assert d['complete']
    far=np.full(len(b),float(line))
    t,sc,x,y,w,h=b.T
    ids=np.flatnonzero((abs(y+h/2-line)<70)&(sc>.4)&(h>45)&(w<.87*h))
    assert np.all(np.diff(t[ids])>=0)
    cap=cv.VideoCapture(str(movie))
    assert cap.isOpened() and cap.get(5)==5
    for sec,a,n in zip(*np.unique(t[ids],return_index=True,return_counts=True)):
        frame=round(5*sec)
        while cap.get(1)<frame:assert cap.grab()
        ok,img=cap.read()
        assert ok and cap.get(1)==frame+1
        for j in ids[a:a+n]:
            edge=link.sideline_at(img,line,x[j])
            if edge is not None:far[j]=edge
    cap.release()
    z=route.reid.features(crops)
    if src.with_suffix('.scores.npz').exists():
        with np.load(src.with_suffix('.scores.npz')) as s:
            prior=link.link(b,s['z'],s['prob'],far)
        saved=json.loads(src.with_suffix('.linked.json').read_bytes())
        assert [(r['t'],r['row']) for r in prior]==[(r['t'],r['row']) for r in saved]
        print('matched saved linkage',k,len(prior),flush=True)
    with dest.open('xb') as out:np.savez(out,b=b,z=z,far=far)
    print('ready',k,line,len(b),len(ids),flush=True)

def seed(b,rows,score):
    by_time={}
    for j,t in enumerate(b[:,0]):by_time.setdefault(int(t),[]).append(j)
    best={}
    for j in np.flatnonzero(score>0):
        frame,_,_,x,y=rows[j,:5]
        if frame%25:continue
        t=int(frame//25)
        seen=np.array(by_time.get(t,[]),int)
        _,_,u,v,w,h=b[seen].T
        ok=seen[(abs(x/2-u)<.4*w)&(y/2>v-.42*h)&(y/2<v+.05*h)]
        if len(ok)==1 and score[j]>best.get(t,(0,))[0]:
            best[t]=score[j],int(ok[0])
    return np.array(sorted(j for _,j in best.values()),int)

def run(k,name,score):
    with np.load(P/f'scene-{k}.npz') as d:b,z,far=d['b'],d['z'],d['far']
    with np.load(P/f'features-{k}.npz') as d:rows=d['fields']
    assert len(rows)==len(score) and np.isfinite(score).all()
    raw=seed(b,rows,score)
    kept,mask=route.presence(b[raw,0],int(b[:,0].max()))
    pos=raw[np.isin(b[raw,0].astype(int),kept)]
    linked=[]
    if len(pos)>=30:
        with np.load(base(k)) as d:model=route.train(b,d['crops'],pos)
        if model is not None:
            prob=model.predict_proba(z[:,6:])[:,1]
            z[:,2]=np.maximum(z[:,2],.30*prob)
            off=~mask[b[:,0].astype(int)]
            z[off,2]=0
            prob[off]=0
            linked=link.link(b,z,prob,far)
    result=dict(raw=len(raw),kept=len(pos),linked=linked)
    assert len({r['t'] for r in linked})==len(linked)
    (P/f'links-{name}-{k}.json').write_text(json.dumps(result))
    print(name,k,len(raw),len(pos),len(linked),flush=True)

def signal(prefix,i,k):
    with np.load(P/f'{prefix}-{i}-{k}.npz') as d:
        raw=d['raw']
        choices=json.loads((P/(f'ranking-{i}.json' if prefix=='adapt' else f'reject-rank-{i}.json')).read_text())
        scores=np.median(raw[:,:,choices[0]['pool']],axis=0)
        assert np.array_equal(scores>=choices[0]['cut'],d['calls'])
        return scores*d['calls']

if __name__=='__main__':
    assert __debug__
    for k in sys.argv[1:]:scene(k)
