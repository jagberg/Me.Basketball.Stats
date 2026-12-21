"""Run two numeral models on the fixed, unlabelled patch addresses."""
import sys,json,time,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from run import cv2 as cv,np,session
from scipy.special import expit
import torch,torchvision
from torch import nn
REF=P.parents[1]/'read-42'
RU=Path.home()/'Movies/GloryLeague/Development/ruzzty'
class Reader(nn.Module):
    def __init__(self):
        super().__init__()
        self.backbone=torchvision.models.efficientnet_b0(weights=None)
        self.backbone.classifier=nn.Identity()
        self.proj=nn.Linear(1280,256)
        self.lstm=nn.LSTM(256,128,2,batch_first=True,bidirectional=True)
        self.head_tens=nn.Linear(256,10)
        self.head_ones=nn.Linear(256,10)
        self.load_state_dict(torch.load(P/'digits/best_temporal.pt',map_location='cpu',weights_only=True)['model'],strict=True)
        self.eval()
    @torch.inference_mode()
    def read(self,tiles):
        x=torch.from_numpy(np.stack(tiles)).float().permute(0,3,1,2)/255
        x=torchvision.transforms.functional.normalize(x,[.485,.456,.406],[.229,.224,.225])
        z=self.proj(self.backbone(x)).reshape(-1,8,256)
        out={}
        for mode,features in [('linear',z),('relu',z.relu())]:
            seq,(h,_)=self.lstm(features)
            for kind,v in [('hidden',torch.cat([h[-2],h[-1]],1)),('mean',seq.mean(1)),('last',seq[:,-1])]:
                p=(self.head_tens(v).softmax(1)[:,:,None]*self.head_ones(v).softmax(1)[:,None,:]).flatten(1)
                out[mode+'_'+kind]=torch.stack((p.argmax(1),p.amax(1),p[:,35],p[:,42]),1).tolist()
        return out

def patch(im,x,y,s,size):
    return cv.cvtColor(cv.resize(cv.getRectSubPix(im,(s,s),(float(x),float(y))),(size,size)),cv.COLOR_BGR2RGB)
def number(net,tile):
    X=np.ascontiguousarray(((tile.astype('f')/255-.5)/.25).transpose(2,0,1)[None])
    heat,wh,off=net.run(None,{'image':X})
    z=expit(heat[0,0])
    peaks=(z==cv.dilate(z,np.ones((3,3),'u1')))&(z>=.03)
    boxes=[]
    for y,x in zip(*np.nonzero(peaks)):
        a,b=(off[0,:,y,x]+[x,y])/96
        u,v=np.maximum(0,wh[0,:,y,x])/96
        if u>0 and v>0 and np.hypot(a-.5,b-.5)<.13:boxes.append([float(z[y,x]),float(a),float(b),float(u),float(v)])
    return max(boxes,default=None)

def track(frames,x,y,s):
    pos={3:(x,y)}
    gray=[cv.cvtColor(im,cv.COLOR_BGR2GRAY)for im in frames]
    for direction in (-1,1):
        for k in range(3+direction,8 if direction==1 else -1,direction):
            j=k-direction
            points=np.array([pos[j]],dtype='f')
            q,ok,e=cv.calcOpticalFlowPyrLK(gray[j],gray[k],points,None,winSize=(21,21),maxLevel=2)
            pos[k]=tuple(q[0])if ok[0,0]and e[0,0]<35 and np.linalg.norm(q-points)<.4*s else pos[j]
    return [patch(im,*pos[k],s,128)for k,im in enumerate(frames)]

def evaluate(cap,addresses,net,reader):
    output={}
    for j,(idx,f,x,y,h)in enumerate(sorted(addresses,key=lambda a:a[1])):
        start=max(0,min(int(f)-3,int(cap.get(7))-8))
        assert cap.set(1,start)
        s=max(20,round(2.55*h)); side=max(168,s*3)
        ox=int(np.clip(round(x-side/2),0,cap.get(3)-side))
        oy=int(np.clip(round(y-side/2),0,cap.get(4)-side))
        frames=[]
        for t in range(start,start+8):
            ok,img=cap.read()
            assert ok and cap.get(1)==t+1
            frames.append(img[oy:oy+side,ox:ox+side].copy())
        x,y=x-ox,y-oy
        view=patch(frames[int(f)-start],x,y,side,384)
        box=number(net,view)
        crops=track(frames,x,y,s)
        batch=crops+[crops[int(f)-start]]*8
        if box:
            _,u,v,bw,bh=box
            batch+=track(frames,x+(u-.5)*side,y+(v-.5)*side,max(18,round(bh*side*2.55)))
        output[idx]=dict(box=box,reads=reader.read(batch))
        if j%60==0:print(j,round(time.monotonic()-tic,2),flush=True)
    return output
if __name__=='__main__':
    cv.setNumThreads(1);torch.set_num_threads(2)
    tic=time.monotonic();reader=Reader();net=session('jersey')
    order=json.loads((REF/'order.json').read_text())['order']
    assert len(order)==576
    for g,film in enumerate(('2026-10-08 Ruzzty Old Boys v Spars.mp4','2026-10-22 Ruzzty Old Boys v QBC Dolphins.mp4')):
        file=RU/'film'/film
        with np.load(RU/'numbers194'/f'{g}.npz',allow_pickle=False)as d:
            assert hashlib.file_digest(file.open('rb'),'sha256').hexdigest()==str(d['source'][0])
            fields=d['fields']
        cap=cv.VideoCapture(str(file),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
        assert [cap.get(k) for k in (3,4,5)]==[1920,1080,25]
        items=[(i,*map(float,fields[j,[0,3,4,6]]))for i,(k,j,_)in enumerate(order)if k==g]
        res=evaluate(cap,items,net,reader)
        cap.release()
        assert len(res)==288
        (P/f'jerseys{g}.json').write_text(json.dumps(res))
        print('done',g,time.monotonic()-tic,flush=True)
