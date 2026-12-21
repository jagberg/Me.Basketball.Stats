"""Run a small wide crop on selected-path gaps only. Validate separately."""
from pathlib import Path
import time,resource,sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from blackout import data,test,baseline,fill
from observe import cv2,schedule,get_points,open_model

def reread(net,g,items,stress):
    tic=time.monotonic()
    plan=list(schedule(g,'wide'))
    cap=cv2.VideoCapture(str(plan[0][0]),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
    assert [cap.get(k)for k in (3,4,5)]==[1280,720,25]
    calls=clips=0
    rows=[]
    for i,q,r in items:
        p=r['prior']
        b=baseline(q)
        dest={}
        _,_,start,end,x,y,w,h=plan[i]
        assert q['window']['start']==start
        if p and sum(v[3]for v in p['body'].values())<=2:
            t=p['frame']
            jobs=[f for f in range(t,min(end,t+21)) if stress or f not in b]
            if jobs:
                clips+=1
                assert cap.set(1,jobs[0])
                for f in range(jobs[0],jobs[-1]+1):
                    assert cap.grab()
                    if f not in jobs:continue
                    ok,img=cap.retrieve()
                    assert ok and cap.get(1)==f+1
                    tile=img[y:y+h,x:x+w]
                    assert tile.shape==(h,w,3)
                    hits,=get_points(net,'rfplus','single',[tile])
                    pt=max(((s,round(u+x,3),round(v+y,3))for s,u,v,k in hits if k==1 and s>=.30),default=None)
                    if pt:dest[f]=pt[1:]
                    calls+=1
        out=dict(r,live=test(p,fill(b,dest)))
        if stress:
            for j in range(20):
                sub={f:v for f,v in b.items()if not p or f-p['frame']not in(j,j+1)}
                out[f'fill{j}']=test(p,fill(sub,dest))
        rows.append(out)
    cap.release()
    timing=dict(g=g,stress=stress,calls=calls,clips=clips,seconds=time.monotonic()-tic)
    print(timing,flush=True)
    return rows,timing

def main():
    cv2.setNumThreads(1)
    items={'N':[],'D':[]}
    for g,i,q,r in data():items[g].append((i,q,r))
    tic=time.monotonic()
    net=open_model('rfplus')
    stats=dict(setup=time.monotonic()-tic,passes=[])
    print('setup',stats['setup'],flush=True)
    for stress in (False,True):
        rows=[]
        for g,group in items.items():
            block,timing=reread(net,g,group,stress)
            stats['passes'].append(timing)
            rows.extend(block)
        assert len(rows)==227
        (P/('stress-live.json' if stress else 'live.json')).write_text(json.dumps(rows,separators=(',',':')))
    stats['rss']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    (P/'runtime.json').write_text(json.dumps(stats,indent=1))
if __name__=='__main__':main()
