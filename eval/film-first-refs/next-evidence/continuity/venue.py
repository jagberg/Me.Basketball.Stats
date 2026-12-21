"""Landmarks only. Work from explicit automatic schedules on four Ruzzty films."""
from pathlib import Path
import sys,os,json,gzip,time,tempfile,subprocess,resource
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from transfer import INPUT
from dense import cv2,detect,digest
from sample import c

def inputs(g):
    if g in INPUT:
        src,schedule,n=INPUT[g]
        rows=json.loads(schedule.read_text())
        assert len(rows)==n
        for r in rows:
            x,y=r['hoop']
            left=round(2*x)-300
            top=round(2*y)-178
            start=round(25*r['time'])-22
            yield src,schedule,start,start+91,max(0,min(1320,left)),max(0,min(570,top))
    else:
        assert g in ('Q','S')
        srcfile=Path(c.GAMES[g][0]).expanduser()
        assert c.sha(srcfile)==c.GAMES[g][1]
        src=Path(json.loads(srcfile.read_text())['video'])
        assert src.name=={'S':'2026-10-08 Ruzzty Old Boys v Spars.mp4','Q':'2026-10-22 Ruzzty Old Boys v QBC Dolphins.mp4'}[g]
        schedule=P.parent/(g+'-fast.json')
        rows=json.loads(schedule.read_text())
        assert len(rows)=={'Q':131,'S':217}[g]
        for r in rows:
            assert r['stop']-r['start']==len(r['chosen'])
            yield src,schedule,r['start'],r['stop'],round(1.5*r['xc'])-300,round(1.5*r['top'])+18

def extract(g,proc,path,limit):
    t=time.monotonic()
    batch=list(inputs(g))
    film,schedule=batch[0][:2]
    common=dict(source=digest(schedule),model=digest(P/'joints.swift'),bytes=film.stat().st_size)
    cap=cv2.VideoCapture(str(film),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
    assert (cap.get(3),cap.get(4),cap.get(5))==(1920,1080,25)
    out=P/'observations'/'venue'/g
    out.mkdir(parents=True,exist_ok=True)
    count=0
    for i,(src,_,start,stop,left,top) in enumerate(batch[:limit]):
        assert src==film and 0<=start<stop<=cap.get(7) and 0<=left<=1320 and 0<=top<=570
        dest=out/f'{i:03}.json.gz'
        meta=dict(**common,i=i,start=start,stop=stop,left=left,top=top)
        if dest.exists():
            with gzip.open(dest) as fp:data=json.load(fp)
            assert data['meta']==meta and len(data['rows'])==stop-start
            continue
        t0=time.monotonic()
        assert cap.set(1,start)
        rows=[]
        for f in range(start,stop):
            ok,img=cap.read()
            assert ok and cap.get(1)==f+1
            poses=[]
            for x in (left,left+240):
                raw=detect(proc,path,img[top:top+510,x:x+360],x,top)
                poses.extend([[[round(a/1.5,3),round(b/1.5,3),conf] for a,b,conf in person]for person in raw])
            rows.append(poses)
            count+=1
        with gzip.open(dest.with_suffix('.tmp'),'wt',compresslevel=2)as fp:
            json.dump(dict(meta=meta,rows=rows,seconds=time.monotonic()-t0),fp,separators=(',',':'))
        dest.with_suffix('.tmp').replace(dest)
        if i%20==0:print('venue',g,i+1,len(batch),count,round(time.monotonic()-t,1),flush=True)
    cap.release()
    print('finished',g,count,round(time.monotonic()-t,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)

if __name__=='__main__':
    with tempfile.TemporaryDirectory()as work:
        exe=Path(work)/'joints'
        subprocess.run(['swiftc',P/'joints.swift','-o',exe],check=True)
        with subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)as proc:
            try:
                for g in sys.argv[1]:
                    extract(g,proc,Path(work)/'crop.png',int(os.environ.get('PROBE_COUNT',0))or None)
            finally:proc.stdin.close()
            assert proc.wait()==0
