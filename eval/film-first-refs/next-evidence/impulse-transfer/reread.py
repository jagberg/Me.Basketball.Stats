"""Time both extra pose passes on real development videos with a frozen prior."""
from pathlib import Path
import sys,json,time,resource,subprocess,tempfile
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from economy import a,parse,solve,layouts
from focus import jobs,detect,saved,cv2,digest,BS

def run(proc,file):
    mode='reread'
    solver=solve
    if '--adaptive' in sys.argv:
        from adaptive import evaluate
        solver=evaluate
        mode='confirmed'
    stats={}
    rows=[]
    ref=a.read(P/('adaptive.json' if mode=='confirmed' else 'economy.json'))
    cap=None
    for g,i,q,row in a.inputs():
        if g not in stats:
            if cap:cap.release()
            assert digest(BS/'joint'/f'{g}.json')==a.read(P.parent/'roles/run.json')[g]['input_sha']
            cap=cv2.VideoCapture(str(saved(g).with_name('film.mp4')),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
            assert [cap.get(k)for k in (3,4,5)]==[1280,720,25]
            stats[g]=dict(views=0,focus=0,wall=0,vision=0)
        s=stats[g]
        tic=time.monotonic()
        w=q['window']
        tight={j:(x,y)for j,x,y in jobs(q)}
        cached={True:{},False:{}}
        def extract(frames,focus):
            if focus:frames=frames & tight.keys()
            out=[[[] for j in range(91)]for k in range(3)]
            for j in frames & cached[focus].keys():
                for k,v in enumerate(cached[focus][j]):out[k][j]=v
            frames=frames-cached[focus].keys()
            if not frames:return out
            assert cap.set(1,w['start']+min(frames))
            for j in range(min(frames),max(frames)+1):
                assert cap.grab()
                if j not in frames:continue
                ok,img=cap.retrieve()
                assert ok and cap.get(1)==w['start']+j+1
                if focus:
                    x,y=tight[j]
                    tiles=[(k,max(0,min(1080,x+dx)),y,200,220) for k,dx in enumerate((0,-45,45))]
                else:
                    tiles=[(k,w['rim_x']-200+dx,0,width,340)for k,layout in enumerate(layouts.values())for dx,width in layout]
                start=time.monotonic()
                for k,x,y,width,h in tiles:
                    crop=img[y:y+h,x:x+width]
                    assert crop.shape==(h,width,3)
                    out[k][j].extend(detect(proc,file,crop,x,y))
                    s['focus' if focus else 'views']+=1
                cached[focus][j]=[v[j]for v in out]
                s['vision']+=time.monotonic()-start
            return out
        row['live']=solver(g,i,q,parse(row['previous']),8,extract)
        s['wall']+=time.monotonic()-tic
        rows.append(row)
        if i%25==0:print(g,i,s,flush=True)
    cap.release()
    stats['python_peak_bytes']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if '--repeat' in sys.argv:
        assert mode=='confirmed'
        mode='repeat'
    (P/(mode+'-time.json')).write_text(json.dumps(stats,indent=1))
    dst=P/(mode+'.json')
    dst.write_text(json.dumps(rows,separators=(',',':')))
    diff=[(x['g'],x['window']['contact'])for x,y in zip(a.read(dst),ref,strict=True)if x['window']!=y['window']or x['live']!=y['8']]
    print(stats,'different',diff)
    assert not diff

if __name__=='__main__':
    with tempfile.TemporaryDirectory()as work:
        exe=Path(work)/'joints'
        subprocess.run(['swiftc',a.C/'joints.swift','-o',exe],check=True)
        with subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)as proc:
            try:run(proc,Path(work)/'crop.png')
            finally:proc.stdin.close()
            assert proc.wait()==0
