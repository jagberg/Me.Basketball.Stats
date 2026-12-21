"""Measure temporal agreement with the source despite re-encoding or a caption."""
import json
from pathlib import Path
import cv2 as cv
import numpy as np
P=Path(__file__).resolve().parent
HOME=Path.home()/'Movies/GloryLeague/Development/ruzzty'
cv.setNumThreads(1)

def sample(cap,n):
    frames=[]
    for _ in range(n):
        ok,x=cap.read()
        if not ok:raise IOError('incomplete video')
        gray=cv.cvtColor(cv.resize(x,(192,108),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
        frames.append(gray[20:88,10:182])
    return np.asarray(frames,dtype='f')

def check(k):
    f=Path((P/f'fresh-{k}.log').read_text().splitlines()[0].split()[1])
    assert f.parent==HOME
    manifest=json.loads((f/'highlights.json').read_text())
    report=json.loads((f/'analysis.json').read_text())
    assert manifest['video']==report['video']
    assert Path(report['video']).parent in (HOME/'film-720-control',HOME/'film-1080-from-720')
    source=cv.VideoCapture(report['video'])
    reel=cv.VideoCapture(str(f/'highlights.mp4'))
    seen=[]
    try:
        assert reel.get(5)==source.get(5)==manifest['fps']==25
        assert reel.get(7)==manifest['frames']
        for seg in manifest['segments']:
            n=seg['stop']-seg['first']
            assert int(reel.get(1))==seg['reel_frame'] and seg['first']>=5
            for idx in seg['events']:
                assert seg['first']<=round(report['events'][idx]['t']*25)<seg['stop']
                seen.append(idx)
            assert source.set(1,seg['first']-5)
            a=sample(source,n+10)
            b=sample(reel,n)
            errors=np.array([np.abs(a[j:j+n]-b).mean() for j in range(11)])
            print(k,seg['first'],n,int(errors.argmin())-5,round(float(errors[5]),3),round(float(np.delete(errors,5).min()),3),flush=True)
            assert errors[5]<np.delete(errors,5).min()
        assert int(reel.get(1))==manifest['frames']
        assert sorted(seen)==[i for i,e in enumerate(report['events']) if e['status'] in ('Probable','Confirmed')]
    finally:
        source.release()
        reel.release()

if __name__=='__main__':
    assert __debug__
    for k in ['rs-repeat','rq-recover','j9-recover']:check(k)
