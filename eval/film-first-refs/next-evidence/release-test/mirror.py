"""Flip the existing six automatic crop schedules and return original coordinates."""
from pathlib import Path
import sys,time,gzip,json,tempfile,subprocess,resource
P=Path(__file__).resolve().parent
I=P.parent/'impulse-transfer'
sys.path[:0]=[str(I),str(P.parent/'continuity')]
from observe import schedule,cv2,open_model,get_points,FILES,c
from dense import detect
def restore(person,x,y,w,scale):
    assert len(person)==11
    return [[round((x+w-person[j][0])/scale,4),round((y+person[j][1])/scale,4),person[j][2]]
            for j in (0,2,1,4,3,6,5,8,7,10,9)]

def run(net,proc,file,g):
    t=time.monotonic()
    jobs=list(schedule(g,'wide'))
    src,manifest=jobs[0][:2]
    assert len(jobs)==dict(N=118,D=109,W=173,A=289,S=217,Q=131)[g]
    cap=cv2.VideoCapture(str(src),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
    scale=1 if g in 'ND'else 1.5
    assert [cap.get(k)for k in (3,4,5)]==[1280*scale,720*scale,25]
    home=P/'numeric'/g
    home.mkdir(parents=True,exist_ok=True)
    pin=dict(schedule=c.sha(manifest),movie=src.stat().st_size,model=FILES['rfplus'][1],vision=c.sha(P.parent/'continuity/joints.swift'))
    count=0
    for i,(_,_,start,end,x,y,w,h)in enumerate(jobs):
        dest=home/f'{i:03}.json.gz'
        meta=dict(**pin,start=start,end=end,x=x,y=y,w=w,h=h,scale=scale)
        if dest.exists():
            with gzip.open(dest)as f:old=json.load(f)
            assert old['meta']==meta and len(old['rows'])==end-start
            continue
        assert cap.set(1,start)
        rows=[]
        for f in range(start,end):
            ok,img=cap.read()
            assert ok and cap.get(1)==f+1
            tile=cv2.flip(img[y:y+h,x:x+w],1)
            assert tile.shape==(h,w,3)
            hits,=get_points(net,'rfplus','single',[tile])
            balls=[[s,round((x+w-u)/scale,4),round((y+v)/scale,4)]for s,u,v,k in hits if k==1]
            poses=[restore(p,x,y,w,scale)for p in detect(proc,file,tile,0,0)]
            rows.append([balls,poses])
            count+=1
        with gzip.open(dest.with_suffix('.tmp'),'wt',compresslevel=2)as f:json.dump(dict(meta=meta,rows=rows),f,separators=(',',':'))
        dest.with_suffix('.tmp').replace(dest)
        if i%20==0:print(g,i+1,len(jobs),count,round(time.monotonic()-t,1),flush=True)
    cap.release()
    print('done',g,count,round(time.monotonic()-t,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)

if __name__=='__main__':
    test=[[i,1,.6]for i in range(11)]
    assert restore(restore(test,0,0,20,1),0,0,20,1)==test
    cv2.setNumThreads(1)
    net=open_model('rfplus')
    with tempfile.TemporaryDirectory()as work:
        exe=Path(work)/'joints'
        subprocess.run(['swiftc',P.parent/'continuity/joints.swift','-o',exe],check=True)
        with subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)as proc:
            try:
                for g in 'NDWASQ':run(net,proc,Path(work)/'tile.png',g)
            finally:proc.stdin.close()
            assert proc.wait()==0
