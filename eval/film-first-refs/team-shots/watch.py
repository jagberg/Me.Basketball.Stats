"""Save a steady close-up of the visible rim for the whole game, from the original film. Reads no answers.
Usage: watch.py FILM RUN_FOLDER OUT  (RUN_FOLDER holds proxy.npz with one rim search a second)"""
import json,subprocess,sys,time
from pathlib import Path
import cv2,numpy as np
W=32                                   # rim width in the saved picture; the picture is 6 by 5 rim widths
VIEW=(6*W,5*W)

def track(objects,n):
    """One main rim a second. Side baskets hang higher in the picture than the two in play."""
    raw=objects[(objects[:,1]==10)&(objects[:,5]>14)&(objects[:,5]<42)&(objects[:,2]>.2)]
    floor=.65*np.percentile(raw[raw[:,2]>.38,4],95);rows={}
    for t,_,s,x,y,w,h in raw[raw[:,4]>floor]:
        if t not in rows or s>rows[t][0]:rows[int(t)]=(s,x,y,w)
    keep={}
    for t,(s,x,y,w) in rows.items():
        near=[k for k in (t-1,t+1) if k in rows and abs(rows[k][1]-x)<150]
        if s>.38 or near:keep[t]=(x*2,y*2,w*2)
    return keep

def fill(keep,proxy,n,least=.72):
    """Find the basket every second from this game's own clear sightings, and correct sightings of the board square."""
    cap=cv2.VideoCapture(str(proxy));grays={};i=0
    while cap.grab():
        if i%5==0:grays[i//5]=cv2.cvtColor(cap.retrieve()[1],cv2.COLOR_BGR2GRAY)
        i+=1
    def match(im,ref,rx,ry):
        patch,u,v,x,y,w,_=ref;left,top=int(max(0,x-u-rx)),int(max(0,y-v-ry));area=im[top:int(y-v)+patch.shape[0]+ry,left:int(x-u)+patch.shape[1]+rx]
        if area.shape[0]<patch.shape[0] or area.shape[1]<patch.shape[1]:return 0,0,0
        _,s,_,(i,j)=cv2.minMaxLoc(cv2.matchTemplate(area,patch,cv2.TM_CCOEFF_NORMED));return s,left+i+u,top+j+v
    bins={};refs=[]
    for t,(x,y,w) in keep.items():bins.setdefault(int(x//90),[]).append(t)
    for k,ts in sorted(bins.items()):
        if len(ts)<4:continue
        for t in np.array(ts)[np.linspace(0,len(ts)-1,min(7,len(ts))).astype(int)]:
            x,y,w=(v/2 for v in keep[int(t)]);im=grays[int(t)];a,b,c,d=int(max(0,y-2.2*w)),int(y+1.3*w),int(max(0,x-2.4*w)),int(min(960,x+2.4*w))
            if d-c>2.5*w:refs.append((im[a:b,c:d],x-c,y-a,x,y,w,int(t)))
    votes=[];seen=[]                                     # which references agree, at each camera position
    for r in refs:
        c=0;where=[]
        for j,q in enumerate(refs):
            if q is r or abs(q[3]-r[3])>110:continue
            v,x,y=match(grays[r[6]],q,125,30)
            if v>least:c+=np.hypot(x-r[3],y-r[4])<.3*r[5];where.append((j,(x-r[3])/r[5],(y-r[4])/r[5]))
        votes.append(c);seen.append(where)
    # The painted square on the board is the usual wrong sighting, and the rim is always below it.
    below=[sum(votes[j]>=2 and abs(u)<1.3 and .3<v<1.6 for j,u,v in w) for w in seen]
    good=[r for r,c,d in zip(refs,votes,below) if c>=2 and d<2]
    out=dict(keep);added=moved=0
    for t in range(n):
        if t not in grays:continue
        use=[r for r in good if t not in keep or abs(r[3]-keep[t][0]/2)<100];best=(least,None)
        if t in keep and len(use)>4:use=sorted(use,key=lambda r:abs(r[3]-keep[t][0]/2))[:4]
        for r in use:
            s,x,y=match(grays[t],r,55,22)
            if s>best[0]:best=(s,(x*2,y*2,r[5]*2))
        if not best[1]:continue
        if t not in keep:out[t]=best[1];added+=1
        elif np.hypot(best[1][0]-keep[t][0],best[1][1]-keep[t][1])>.3*keep[t][2]:out[t]=best[1];moved+=1
    return out,(added,moved,len(good),len(refs))

def main(film,run,out):
    cv2.setNumThreads(2);start=time.monotonic();out.mkdir(parents=True,exist_ok=False)
    with np.load(run/'proxy.npz') as z:n=int(z['seconds']);rims=track(z['objects'],n)
    rims,added=fill(rims,run/'proxy.mp4',n)
    dec=subprocess.Popen(['ffmpeg','-v','error','-threads','4','-i',str(film),'-an','-vf',r'select=not(mod(n\,2))','-fps_mode','passthrough','-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE,bufsize=1<<24)
    enc=subprocess.Popen(['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','bgr24','-s','%dx%d'%VIEW,'-r','25','-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-g','25','-threads','2',str(out/'rim.mp4')],stdin=subprocess.PIPE)
    rows=[];template=None;size=1920*1080*3;i=-1
    while True:
        raw=dec.stdout.read(size)
        if len(raw)<size:break
        i+=1;frame=2*i;t=frame/25;a=int(t);im=np.frombuffer(raw,np.uint8).reshape(1080,1920,3)
        p,q=rims.get(a),rims.get(a+1)
        if p and q and abs(p[0]-q[0])<320:k=t-a;x,y,w=(np.array(p)*(1-k)+np.array(q)*k)
        elif p and t-a<.5:x,y,w=p
        elif q and a+1-t<.5:x,y,w=q
        else:template=None;continue
        gray=None;score=1.
        half=lambda u,v,r,s:cv2.cvtColor(im[max(0,int(v-s)):int(v+s),max(0,int(u-r)):int(u+r)][::2,::2],cv2.COLOR_BGR2GRAY)
        if t==a and p:template=(half(x,y,1.5*w,w),);      # a fresh sighting resets the picture to match
        elif template is not None:
            search=half(x,y,2.3*w,1.8*w)
            if all(b>c for b,c in zip(search.shape,template[0].shape)):
                res=cv2.matchTemplate(search,template[0],cv2.TM_CCOEFF_NORMED);_,score,_,(u,v)=cv2.minMaxLoc(res)
                if score>.5:
                    left,top=max(0,int(x-2.3*w)),max(0,int(y-1.8*w));x,y=left+2*u+template[0].shape[1],top+2*v+template[0].shape[0]
        m=np.float32([[W/w,0,3*W-x*W/w],[0,W/w,3*W-y*W/w]])
        enc.stdin.write(cv2.warpAffine(im,m,VIEW,flags=cv2.INTER_AREA if w>W else cv2.INTER_LINEAR).tobytes())
        rows.append((frame,x,y,w,score))
    enc.stdin.close();assert enc.wait()==0 and dec.wait()==0
    np.save(out/'rows.npy',np.array(rows,np.float32))
    (out/'info.json').write_text(json.dumps(dict(seconds=round(time.monotonic()-start,1),pictures=len(rows),film_seconds=n,recovered=added))+'\n');print(film.name,len(rows),round(time.monotonic()-start,1))

if __name__=='__main__':main(*(Path(a).expanduser().resolve() for a in sys.argv[1:4]))
