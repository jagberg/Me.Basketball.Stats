"""Vision observations at automatic rim windows. No evaluation imports or marks."""
from pathlib import Path
import sys,time,json,gzip,subprocess,tempfile,hashlib,resource
import numpy as np
import cv2
P=Path(__file__).resolve().parent
BS=P.parents[1]/'ball-study'
sys.path.insert(0,str(BS))
from sample import saved
layouts={'split':[(0,240),(160,240)],'wide':[(0,400)],'center':[(80,240)]}

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def detect(proc,path,crop,x,y):
    assert cv2.imwrite(str(path),crop,[cv2.IMWRITE_PNG_COMPRESSION,0])
    print(path,file=proc.stdin,flush=True)
    pts=json.loads(proc.stdout.readline())
    if not pts:return []
    a=np.asarray(pts)
    assert a.shape[1:]==(11,3) and np.isfinite(a).all()
    a[:,:,:2]*=crop.shape[1::-1]
    a[:,:,:2]+=[x,y]
    return a.round(4).tolist()

def measure(proc,path,g,mode):
    start=time.monotonic()
    assert g in ('N','D')
    src=BS/'joint'/(g+'.json')
    sha=digest(src)
    assert sha==json.loads((P.parent/'roles/run.json').read_text())[g]['input_sha']
    plan=[q['window'] for q in json.loads(src.read_text())]
    film=saved(g).with_name('film.mp4')
    cap=cv2.VideoCapture(str(film),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
    assert (cap.get(3),cap.get(4),cap.get(5))==(1280,720,25)
    home=P/'observations'/mode/g
    home.mkdir(parents=True,exist_ok=True)
    calls=frames=0
    for i,w in enumerate(plan):
        dst=home/f'{i:03}.json.gz'
        metadata=dict(window=w,source=sha,layout=layouts[mode],model=digest(P/'joints.swift'))
        if dst.exists():
            with gzip.open(dst) as fp:old=json.load(fp)
            assert old['meta']==json.loads(json.dumps(metadata)) and len(old['rows'])==91
            continue
        t=time.monotonic()
        assert cap.set(1,w['start'])
        rows=[]
        for f in range(w['start'],w['stop']):
            ok,img=cap.read()
            assert ok and cap.get(1)==f+1
            row=[]
            for dx,width in layouts[mode]:
                x=w['rim_x']-200+dx
                row.extend(detect(proc,path,img[:340,x:x+width],x,0))
                calls+=1
            rows.append(row)
            frames+=1
        assert len(rows)==91
        if not any(rows):
            print('no pose',g,mode,i,'nonempty pixel range',int(img.min()),int(img.max()),flush=True)
        with gzip.open(dst.with_suffix('.tmp'),'wt',compresslevel=2)as fp:
            json.dump(dict(meta=metadata,rows=rows,seconds=time.monotonic()-t),fp,separators=(',',':'))
        dst.with_suffix('.tmp').replace(dst)
        if i%10==0:print(g,mode,i+1,len(plan),frames,calls,round(time.monotonic()-start,2),flush=True)
    cap.release()
    print('finished',g,mode,frames,calls,round(time.monotonic()-start,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as work:
        exe=Path(work)/'joints'
        subprocess.run(['swiftc',P/'joints.swift','-o',exe],check=True)
        with subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)as proc:
            try:
                for mode in sys.argv[1:]:
                    for g in 'ND':measure(proc,Path(work)/'crop.png',g,mode)
            finally:proc.stdin.close()
            assert proc.wait()==0
