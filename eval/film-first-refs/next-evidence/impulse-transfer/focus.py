"""Tighter anonymous pose views based on the automatic long path."""
from pathlib import Path
import json,sys,time,tempfile,subprocess,gzip
from statistics import median
P=Path(__file__).resolve().parent
C=P.parent/'continuity'
sys.path.insert(0,str(C))
from dense import detect,saved,cv2,digest,BS

def jobs(q):
    w=q['window']
    c=round(w['contact']*25)-w['start']
    points={j:p[0][1:3] for j,p in enumerate(q['query']['long'])if p}
    for j in range(max(0,c-3),min(c+68,91)):
        nearby=[pt for k,pt in points.items()if abs(k-j)<=6]
        if not nearby:continue
        x,y=map(median,zip(*nearby))
        yield j,round(x)-100,max(0,min(500,round(y)-86))

def run(proc,file,g,radius):
    src=BS/'joint'/(g+'.json')
    sha=digest(src)
    assert sha==json.loads((C.parent/'roles/run.json').read_bytes())[g]['input_sha']
    cap=cv2.VideoCapture(str(saved(g).with_name('film.mp4')),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
    assert [cap.get(k)for k in (3,4,5)]==[1280,720,25]
    schedule=json.loads((P/f'schedule{radius}.json').read_bytes())[g] if radius else None
    home=P/'measurements'/(f'bounded{radius}' if radius else 'focus')/g
    home.mkdir(parents=True,exist_ok=True)
    tic=time.monotonic()
    calls=0
    for i,q in enumerate(json.loads(src.read_bytes())):
        w=q['window']
        jobs_by_frame={j:(x,y)for j,x,y in jobs(q)}
        if schedule is not None:
            jobs_by_frame={j:jobs_by_frame[j] for j in schedule[i]}
        dest=home/f'{i:03}.json.gz'
        if dest.exists():
            with gzip.open(dest) as fp:last=json.load(fp)
            assert last['window']==w and last['input']==sha and sorted(map(int,last['views']))==sorted(jobs_by_frame)
            continue
        out={}
        if jobs_by_frame:
            assert cap.set(1,w['start']+min(jobs_by_frame))
            for j in range(min(jobs_by_frame),max(jobs_by_frame)+1):
                assert cap.grab()
                if j not in jobs_by_frame:continue
                ok,img=cap.retrieve()
                assert ok and cap.get(1)==w['start']+j+1
                x,y=jobs_by_frame[j]
                out[j]=[]
                for shift in [0,-45,45]:
                    u=max(0,min(1080,x+shift))
                    tile=img[y:y+220,u:u+200]
                    assert tile.shape==(220,200,3)
                    out[j].append(detect(proc,file,tile,u,y))
                    calls+=1
        with gzip.open(dest.with_suffix('.tmp'),'wt',compresslevel=2) as fp:json.dump(dict(input=sha,window=w,views=out),fp,separators=(',',':'))
        dest.with_suffix('.tmp').replace(dest)
        if i%10==0:print(g,i+1,calls,round(time.monotonic()-tic,2),flush=True)
    cap.release()
    print('done',g,calls,round(time.monotonic()-tic,2),flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory()as work:
        exe=Path(work)/'joints'
        subprocess.run(['swiftc',C/'joints.swift','-o',exe],check=True)
        with subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)as proc:
            try:
                for g in 'ND':run(proc,Path(work)/'crop.png',g,int(sys.argv[1]) if len(sys.argv)>1 else 0)
            finally:proc.stdin.close()
            assert proc.wait()==0
