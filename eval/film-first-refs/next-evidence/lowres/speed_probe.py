"""Compare CPU decode settings on identical input frames with a digest check."""
from pathlib import Path
import time,hashlib
import cv2 as cv
p=Path.home()/'Movies/GloryLeague/Development/ruzzty/film-720-control/2026-10-08 Ruzzty Old Boys v Spars.mp4'
cv.setNumThreads(1)
for count in (9,1):
    seen=set()
    for threads in (3,6,10):
        start=time.monotonic()
        cap=cv.VideoCapture(str(p),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,threads])
        assert cap.get(5)==25
        digest=hashlib.sha256()
        for n in range(5000):
            assert cap.grab()
            if min(n%25,25-n%25)<=count//2:
                ok,im=cap.retrieve()
                assert ok
                digest.update(im[::17,::17].tobytes())
        cap.release()
        seen.add(digest.hexdigest())
        print(count,threads,round(time.monotonic()-start,2),digest.hexdigest()[:12],flush=True)
    assert len(seen)==1
