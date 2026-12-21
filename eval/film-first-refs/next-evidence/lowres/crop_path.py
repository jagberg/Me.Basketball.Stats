"""No review inputs. Native-window schedule on the compressed October films."""
import sys,time,json
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from net_pulse import cv,np,HOME
from prior import earlier
from second import detector_session
from scipy.special import expit
cv.setNumThreads(1)

def observe(net,img,x,y,w):
    a=int(np.clip(x-320,0,img.shape[1]-640))
    b=int(np.clip(y-320,0,img.shape[0]-640))
    view=img[b:b+640,a:a+640,::-1].astype('f')
    z=(view/255-np.array([.485,.456,.406],'f'))/np.array([.229,.224,.225],'f')
    boxes,logits=net.run(None,{'input':np.ascontiguousarray(z.transpose(2,0,1)[None])})
    probs=expit(logits[0])
    calls=[]
    for j in np.flatnonzero((probs[:,1]>.12)&(probs.argmax(1)==1)):
        u,v,dx,dy=boxes[0,j]*640
        rx=(u+a-x)/w
        ry=(v+b-y)/w
        if abs(rx)<=2 and abs(ry)<=2.5 and .15<dx/w<.95 and .15<dy/w<.95:
            calls.append([round(float(t),4) for t in (probs[j,1],rx,ry,dx/w,dy/w)])
    return sorted(calls,reverse=True)

def track(net,cap,e):
    x,y=np.rint(np.array(e['hoop'])*2).astype(int)
    w=round(e['width']*2)
    if w<16 or x<2*w or x+2*w>=1920 or y<2*w or y+w>=1080:return []
    t=round(e['t']*25)
    if not cap.set(1,t-12):raise IOError(t)
    frames=[]
    for k in range(29):
        ok,img=cap.read()
        if not ok:return []
        frames.append(img)
    crop=cv.cvtColor(frames[12][y-2*w:y+w,x-2*w:x+2*w],cv.COLOR_BGR2GRAY)
    result=[]
    for step in (-1,1):
        u,v=x,y
        for j in range(11 if step<0 else 12,-1 if step<0 else 29,step):
            im=frames[j]
            l,b=max(0,u-3*w),max(0,v-3*w)
            area=im[b:v+2*w,l:u+3*w]
            if any(i<h for i,h in zip(area.shape,crop.shape)):break
            cc=cv.matchTemplate(cv.cvtColor(area,cv.COLOR_BGR2GRAY),crop,cv.TM_CCOEFF_NORMED)
            _,s,_,(dx,dy)=cv.minMaxLoc(cc)
            if s<.55:break
            u,v=l+dx+2*w,b+dy+2*w
            result.append([int(t+j-12),observe(net,im,u,v,w)])
    return sorted(result)

def run(net,g):
    reduced=HOME/Path((P/f'fresh-r{g.lower()}-2.log').read_text().splitlines()[0].split()[1]).name
    assert reduced.parent==HOME
    d=json.loads((reduced/'analysis.json').read_bytes())
    todo=[('prior',e['rim']) for e in earlier(reduced,d['events'])]
    todo.extend(('rim',e) for e in json.loads((HOME/f'run163-{g}'/'proxy.rim.json').read_bytes()))
    log=P/f'crop-{g}.jsonl'
    done=set()
    if log.exists():
        for line in log.read_text().splitlines():
            r=json.loads(line)
            done.add((r['source'],r['t']))
    cap=cv.VideoCapture(d['video'],cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,3])
    assert cap.isOpened() and cap.get(3)==1920 and cap.get(5)==25
    start=time.monotonic()
    for n,(key,e) in enumerate(todo):
        if (key,e['t']) in done:continue
        result=track(net,cap,e)
        with log.open('a') as f:print(json.dumps(dict(source=key,t=e['t'],rows=result)),file=f)
        print(g,n,len(todo),len(result),sum(bool(r) for _,r in result),round(time.monotonic()-start,2),flush=True)
    cap.release()

if __name__=='__main__':
    net=detector_session(False)
    for g in 'QS':run(net,g)
