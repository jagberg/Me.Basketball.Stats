"""Reread only requested local frames. Stream fresh pose results into the solver."""
from pathlib import Path
import time,sys,json,tempfile,subprocess,resource
started=time.monotonic()
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from schedule import r,test,schedule
from tiles import selected
from dense import layouts,detect,cv2,saved

def run(proc,path):
    reduced='--tiles' in sys.argv
    name='compact' if reduced else 'bounded'
    method='p2r40' if reduced else 'pad4'
    rows=[]
    stats={}
    cap=None
    for g,i,q,role,points in r.stream():
        if g not in stats:
            if cap:cap.release()
            stats[g]=dict(frames=0,calls=0,clips=0,decode=0,pose=0,solve=0,wall=0)
            cap=cv2.VideoCapture(str(saved(g).with_name('film.mp4')),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
            assert (cap.get(3),cap.get(4),cap.get(5))==(1280,720,25)
        s=stats[g]
        tick=time.monotonic()
        w=q['window']
        base=r.solve(q,role,{})
        jobs=selected(q,base,2,40) if reduced else schedule(q,base,4)
        views=[[[] for j in range(91)] for mode in layouts]
        if jobs:
            a=time.monotonic()
            assert cap.set(1,w['start']+min(jobs))
            s['clips']+=1
            for j in range(min(jobs),max(jobs)+1):
                if j not in jobs:
                    assert cap.grab()
                    continue
                ok,img=cap.read()
                assert ok and cap.get(1)==w['start']+j+1
                s['decode']+=time.monotonic()-a
                s['frames']+=1
                b=time.monotonic()
                for k,tiles in enumerate(layouts.values()):
                    if k and not base:continue
                    for dx,width in tiles:
                        if reduced and (400 if width==400 else dx) not in jobs[j]:continue
                        x=w['rim_x']-200+dx
                        views[k][j].extend(detect(proc,path,img[:340,x:x+width],x,0))
                        s['calls']+=1
                s['pose']+=time.monotonic()-b
                a=time.monotonic()
        ts=time.monotonic()
        result=test(q,views,base) if jobs else base
        s['solve']+=time.monotonic()-ts
        rows.append(dict(g=g,window=w,base=base,**{method:result}))
        s['wall']+=time.monotonic()-tick
        if i%25==0:print(g,i,s['calls'],round(s['wall'],2),flush=True)
    cap.release()
    out=P/(name+'.json')
    out.write_text(json.dumps(rows,separators=(',',':')))
    stats['elapsed']=time.monotonic()-started
    stats['peakRSS']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    (P/(name+'-time.json')).write_text(json.dumps(stats,indent=1))
    print(stats)
    assert stats['N']['calls']+stats['D']['calls']==(6803 if reduced else 9518)
    prior=json.loads((P/('tiles.json' if reduced else 'schedule.json')).read_text())
    diffs=[(a['g'],a['window']['contact'])for a,b in zip(json.loads(out.read_text()),prior,strict=True) if any(a[k]!=b[k]for k in a)]
    print('differences',diffs)
    assert not diffs

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as work:
        exe=Path(work)/'joints'
        subprocess.run(['swiftc',P/'joints.swift','-o',exe],check=True)
        with subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
            try:run(proc,Path(work)/'crop.png')
            finally:proc.stdin.close()
            assert proc.wait()==0
