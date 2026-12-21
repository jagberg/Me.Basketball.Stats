"""Full-rate anonymous native crops from two pre-existing automatic schedules."""
from pathlib import Path
import sys,json,hashlib,os,resource,time,gzip
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
P=Path(__file__).resolve().parent
APP=P.parents[3]
MOVING=APP/'eval/ruzzty-rim-20261220/moving'
sys.path.insert(0,str(MOVING))
from crop_probe import SOURCE,cv2,np,tensor,expit,detector_session
HOME=Path.home()/'Movies/GloryLeague/Development/ruzzty/absence-1080/all-player-pilot'
INPUT={'W':(SOURCE,HOME/'whatever-candidates.json',173),
       'A':(HOME/'aces05/input.mp4',HOME/'aces05/cues.json',289)}
def sha(path):
    with path.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()

def unpack(boxes,raw):
    probs=expit(raw[0])
    classes=probs.argmax(axis=1)
    p=probs.max(axis=1)
    keep=np.isin(classes,[1,4,5,6,7,8,10]) & (p>=.2)
    rows=np.column_stack((classes[keep],p[keep],boxes[0,keep]*520))
    assert rows.shape[1]==6 and np.isfinite(rows).all()
    return rows.round(6).tolist()

def measure(model,g,offset,limit):
    src,schedule,count=INPUT[g]
    assert offset in (0,140)
    cues=json.loads(schedule.read_text())
    assert len(cues)==count
    cap=cv2.VideoCapture(str(src),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
    assert [cap.get(k)for k in (3,4,5)]==[1920,1080,25]
    home=P/'observations'/('native'+str(offset))/g
    home.mkdir(parents=True,exist_ok=True)
    t=time.monotonic()
    spec=dict(model=sha(APP/'models/rfdetr.onnx'),schedule=sha(schedule),bytes=src.stat().st_size,offset=offset)
    calls=0
    for i,cue in enumerate(cues[:limit]):
        x,y=[round(2*v)for v in cue['hoop']]
        left=max(0,min(1400,x-260))
        top=max(0,min(560,y-260+offset))
        start=round(25*cue['time'])-22
        assert 0<=start and start+91<=cap.get(7)
        meta=dict(**spec,index=i,start=start,x=x,y=y,left=left,top=top)
        dst=home/f'{i:03}.json.gz'
        if dst.exists():
            with gzip.open(dst) as fp:old=json.load(fp)
            assert old['meta']==meta and len(old['rows'])==91
            continue
        begin=time.monotonic()
        assert cap.set(1,start)
        rows=[]
        for f in range(start,start+91):
            ok,img=cap.read()
            assert ok and cap.get(1)==f+1
            tile=img[top:top+520,left:left+520]
            assert tile.shape==(520,520,3)
            rows.append(unpack(*model.run(None,{'input':tensor(tile)})))
            calls+=1
        seconds=time.monotonic()-begin
        with gzip.open(dst.with_suffix('.tmp'),'wt',compresslevel=2) as fp:
            json.dump(dict(meta=meta,rows=rows,seconds=seconds),fp,separators=(',',':'))
        dst.with_suffix('.tmp').replace(dst)
        if i%10==0 or limit:print(g,offset,i+1,count,calls,round(time.monotonic()-t,1),round(seconds,2),flush=True)
    cap.release()
    print('finished',g,offset,calls,round(time.monotonic()-t,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)

if __name__=='__main__':
    start=time.monotonic()
    model=detector_session(True)
    print('session',model.get_providers(),round(time.monotonic()-start,2),flush=True)
    limit=int(os.environ.get('PROBE_COUNT',0))or None
    for mode in sys.argv[1:]:
        for g in 'WA':measure(model,g,int(mode),limit)
