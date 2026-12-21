"""Run pinned offline detectors on the frozen development observation schedules."""
from pathlib import Path
import sys,os,resource,gzip,json,time,hashlib
P=Path(__file__).resolve().parent
C=P.parent/'continuity'
BS=P.parents[1]/'ball-study'
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
sys.path.insert(0,str(BS))
from compare import open_model,get_points,FILES,cv2,c
from sample import saved
import numpy as np

def read(p):return json.loads(p.read_bytes())

def schedule(g,mode):
    if g in ('N','D'):
        src=saved(g).with_name('film.mp4')
        file=BS/'joint'/(g+'.json')
        assert c.sha(file)==read(P.parent/'roles/run.json')[g]['input_sha']
        for i,q in enumerate(read(file)):
            w=q['window']
            width,height=(320,300)if mode=='tight' else (480,410)
            yield src,file,w['start'],w['stop'],w['rim_x']-width//2,40 if mode=='tight' else 0,width,height
    elif g in ('S','Q'):
        source=Path(c.GAMES[g][0]).expanduser()
        assert c.sha(source)==c.GAMES[g][1]
        src=Path(read(source)['video'])
        assert src.name=={'S':'2026-10-08 Ruzzty Old Boys v Spars.mp4','Q':'2026-10-22 Ruzzty Old Boys v QBC Dolphins.mp4'}[g]
        file=P.parent/f'{g}-fast.json'
        for q in read(file):
            yield src,file,q['start'],q['stop'],round(1.5*q['xc'])-336,round(1.5*q['top']),672,546
    else:
        assert g in ('W','A')
        base=Path.home()/'Movies/GloryLeague/Development/ruzzty/absence-1080'
        file=base/'all-player-pilot'/('aces05/cues.json' if g=='A'else 'whatever-candidates.json')
        src=base/('all-player-pilot/aces05/input.mp4'if g=='A'else 'native/2026-11-19 Ruzzty Old Boys v whatever.mp4')
        for q in read(file):
            f=round(q['time']*25)-22
            x,y=[round(2*v)for v in q['hoop']]
            yield src,file,f,f+91,max(0,min(1400,x-260)),max(0,min(560,y-120)),520,520

def run(net,name,g,mode):
    t=time.monotonic()
    plan=list(schedule(g,mode))
    assert len(plan)==dict(N=118,D=109,S=217,Q=131,W=173,A=289)[g]
    src,source=plan[0][:2]
    cap=cv2.VideoCapture(str(src),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
    scale=1 if g in ('N','D')else 1.5
    assert [cap.get(k)for k in (3,4,5)]==[1280*scale,720*scale,25]
    base=P/'measurements'/name/mode/g
    base.mkdir(parents=True,exist_ok=True)
    spec=dict(movie_bytes=src.stat().st_size,schedule=c.sha(source),model=FILES[name][1],scale=scale)
    calls=found=0
    for i,(_,_,start,end,x,y,w,h)in enumerate(plan):
        item=base/f'{i:03d}.json.gz'
        meta=dict(**spec,start=start,end=end,x=x,y=y,w=w,h=h)
        if item.exists():
            with gzip.open(item)as fp:old=json.load(fp)
            assert old['meta']==meta and len(old['rows'])==end-start
            continue
        tick=time.monotonic()
        assert cap.set(1,start)
        rows=[]
        for f in range(start,end):
            ok,img=cap.read()
            assert ok and cap.get(1)==f+1
            tile=img[y:y+h,x:x+w]
            assert tile.shape==(h,w,3)
            hits,=get_points(net,name,'single',[tile])
            pts=[[s,round((a+x)/scale,3),round((b+y)/scale,3),k]for s,a,b,k in hits]
            rows.append(pts)
            found+=any(k==1 and s>=.3 for s,a,b,k in pts)
            calls+=1
        with gzip.open(item.with_suffix('.tmp'),'wt',compresslevel=2)as fp:
            json.dump(dict(meta=meta,seconds=time.monotonic()-tick,rows=rows),fp,separators=(',',':'))
        item.with_suffix('.tmp').replace(item)
        if i%10==0:print(name,mode,g,i+1,len(plan),calls,found,round(time.monotonic()-t,2),flush=True)
    cap.release()
    print('done',name,mode,g,calls,found,round(time.monotonic()-t,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)

if __name__=='__main__':
    cv2.setNumThreads(1)
    name=sys.argv[1]
    t=time.monotonic()
    net=open_model(name)
    print('ready',name,net.get_providers(),round(time.monotonic()-t,2),flush=True)
    for spec in sys.argv[2:]:
        mode,games=spec.split('-')
        assert mode in ('wide','tight')
        for g in games:run(net,name,g,mode)
