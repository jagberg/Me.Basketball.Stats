"""Zero-label diagnostic on linked player crops. Not ground truth."""
import sys,time,json
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path[:0]=[str(P),str(P.parents[1]/'ball-study')]
import jerseys as j
from sample import saved
j.cv.setNumThreads(1);j.torch.set_num_threads(2);j.tic=time.monotonic()
reader=j.Reader()
net=j.session('jersey')
for g in 'ND':
    path=saved(g)
    a=json.loads(path.read_bytes())
    last=-10
    items=[]
    for p in a['path']:
        if p.get('source')!='E-BARD' or not p.get('id') or p['t']-last<12:continue
        tick=str(round((p['t']-.04)*5))
        boxes=[v for v in a['people'].get(tick,[])if v[2]==p['id']and abs(v[0]-p['x'])<=5 and abs(v[5]-p['y'])<=5]
        if len(boxes)!=1:continue
        x,y,_,_,_,feet=boxes[0]
        h=2*(feet-y)
        if not 75<=h<=240:continue
        last=p['t']
        items.append((tick,round(25*last),x,y-.17*h,.17*h))
    cap=j.cv.VideoCapture(str(path.with_name('film.mp4')),j.cv.CAP_FFMPEG,[j.cv.CAP_PROP_N_THREADS,2])
    assert [cap.get(k)for k in (3,4,5)]==[1280,720,25]
    rows=j.evaluate(cap,items,net,reader)
    cap.release()
    print(g,len(rows),time.monotonic()-j.tic,flush=True)
    (P/f'jerseys{g}.json').write_text(json.dumps(rows))
