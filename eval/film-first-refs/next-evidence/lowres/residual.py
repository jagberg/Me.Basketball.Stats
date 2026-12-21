"""Test residual net motion after the ball is clear of the basket."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from july_path import cv,np,HOME,follow,route

def residual(a,b):
    flow=cv.calcOpticalFlowFarneback(a,b,None,.5,2,9,3,5,1.1,0)
    left,right=flow[9:39,3:22],flow[9:39,74:93]
    ref=np.median(np.hstack((left,right)).reshape(-1,2),axis=0)
    mag=np.linalg.norm(flow-ref,axis=2)
    def diff(x):
        return x[9:39,31:65].mean()-max(x[9:39,3:22].mean(),x[9:39,74:93].mean())
    return [diff(cv.absdiff(a,b)),diff(mag)]

def test(strip,path):
    region={k:cv.cvtColor(img,cv.COLOR_BGR2GRAY) for k,img in strip.items()}
    def seq(start,end):
        return np.array([residual(region[k-1],region[k]) for k in range(start,end)
                         if k in region and k-1 in region])
    pre=seq(path[1]-10,path[1]-2)
    post=seq(path[-1]+2,path[-1]+10)
    if min(len(pre),len(post))<6:return None
    noise=np.maximum(np.median(pre,axis=0),0)
    above=(post-noise)>=[3,.5]
    return dict(delta=int(above[:,0].sum()),flow=int(above[:,1].sum()),both=int(above.all(axis=1).sum()))

def read(f):return json.loads(f.read_bytes())
def run(k,use_native):
    folder=Path((P/f'fresh-{k}-paired.log').read_text().splitlines()[0].split()[1])
    assert folder.parent==HOME
    if use_native:
        old=HOME/f'run163-{k[-1].upper()}'
        with np.load(old/'proxy.npz') as z:obj=z['objects']
        crops={r['t']:r['rows'] for r in map(json.loads,(P/f'crop-{k[-1].upper()}.jsonl').read_text().splitlines()) if r['source']=='rim'}
        todo=[(e['t'],e,route(crops[e['t']],.30)) for e in read(old/'proxy.rim.json')]
    else:
        with np.load(folder/'proxy.lift.npz') as z:obj=z['objects']
        obj[:,0]/=5
        todo=[(r['t'],r['anchor'],r.get('cross')) for r in read(P/f'from-lift-{k}.json')]
    cap=cv.VideoCapture(read(folder/'analysis.json')['video'],cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,3])
    assert cap.isOpened()
    results=[]
    try:
        for t,e,path in todo:
            if not path:continue
            _,strip=follow(cap,e,obj,after=40)
            results.append(dict(t=t,test=test(strip,path)))
    finally:cap.release()
    print(k,use_native,len(results),sum(bool(q['test']) for q in results),flush=True)
    return results

if __name__=='__main__':
    assert test({},[1,2,3,4]) is None
    assert residual(np.zeros((48,96),'u1'),np.zeros((48,96),'u1'))==[0,0]
    out={k:run(k,True) for k in ('rs','rq')}
    out.update({'lift-'+k:run(k,False) for k in ('rs','rq','j2','j9')})
    (P/'residual.json').write_text(json.dumps(out))
