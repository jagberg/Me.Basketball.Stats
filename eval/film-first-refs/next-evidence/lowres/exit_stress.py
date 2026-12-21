"""Re-test the exit trigger with independent native detections and shifted clearance times."""
import sys,json,time
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from residual import HOME,follow,test,route,np,cv,read
from crop_path import track,detector_session

def run(k,native,net):
    old=HOME/f'run163-{k}'
    if native:folder=old
    else:
        folder=Path((P/f'fresh-r{k.lower()}-paired.log').read_text().splitlines()[0].split()[1])
        assert folder.parent==HOME
    with np.load(old/'proxy.npz') as z:obj=z['objects']
    film=read(folder/'analysis.json')['video']
    cap=cv.VideoCapture(film,cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,3])
    assert cap.isOpened() and (cap.get(3),cap.get(4),cap.get(5))==(1920,1080,25)
    cache=P/f'crop-{k}.jsonl'
    if native:cache=P/f'crop-native-{k}.jsonl'
    done={r['t']:r['rows'] for r in map(json.loads,cache.read_text().splitlines()) if r['source']=='rim'} if cache.exists() else {}
    out=[]
    start=time.monotonic()
    try:
        for i,e in enumerate(read(old/'proxy.rim.json')):
            t=e['t']
            if t not in done:
                assert native and net is not None
                rows=track(net,cap,e)
                with cache.open('a') as stream:print(json.dumps(dict(source='rim',t=t,rows=rows)),file=stream)
                done[t]=rows
            path=route(done[t],.30)
            if path:
                _,strip=follow(cap,e,obj,after=40)
                values=[test(strip,path[:-1]+[path[-1]+offset]) for offset in (-2,-1,0,1,2)]
                out.append(dict(t=t,tests=values))
            if i%20==0:print(k,native,i,len(out),round(time.monotonic()-start,1),flush=True)
    finally:cap.release()
    if not native:
        prior=read(P/'residual.json')['r'+k.lower()]
        assert prior==[dict(t=e['t'],test=e['tests'][2]) for e in out]
    level='native' if native else 'low'
    (P/f'exit-{level}{k}.json').write_text(json.dumps(out))
    print(k,level,'done',len(done),len(out),round(time.monotonic()-start,1),flush=True)

if __name__=='__main__':
    assert __debug__
    for k in 'SQ':run(k,False,None)
    net=detector_session(True)
    for k in 'QS':run(k,True,net)
