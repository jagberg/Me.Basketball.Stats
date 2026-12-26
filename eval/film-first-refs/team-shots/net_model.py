"""A small picture model: is a try a make, a miss or not a shot? Taught on labelled strips from other games."""
import json,sys
from pathlib import Path
import cv2,numpy as np,torch
from torch import nn
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import count
N=16;SIZE=40;LAB='XMN'

def clip(cap,rows,t):
    """16 pictures from 0.24 s before the ball is nearest the rim, with the still background taken away."""
    ft=rows[:,0]/25;out=[]
    lo=max(0,int(np.searchsorted(ft,t-.8)));cap.set(1,lo);buf={}
    for i in range(lo,min(len(ft),lo+34)):
        ok,im=cap.read()
        if not ok or ft[i]>t+1.5:break
        buf[i]=cv2.resize(im[44:156,40:152],(SIZE,SIZE),interpolation=cv2.INTER_AREA)
    if len(buf)<5:return np.zeros((6,N,SIZE,SIZE),np.float32)
    bg=np.median(np.stack(list(buf.values())),0)
    for k in range(N):
        a=t-.24+.08*k;i=min(buf,key=lambda i:abs(ft[i]-a));im=buf[i].astype(np.float32) if abs(ft[i]-a)<.1 else bg
        out.append(np.concatenate([(im-110)/60,(im-bg)/40],2))
    return np.stack(out).transpose(3,0,1,2).astype(np.float32)

class Net(nn.Module):
    def __init__(s):
        super().__init__();c=lambda a,b,st:nn.Sequential(nn.Conv3d(a,b,3,stride=st,padding=1,bias=False),nn.BatchNorm3d(b),nn.ReLU())
        s.f=nn.Sequential(c(6,16,(1,2,2)),c(16,24,(1,2,2)),c(24,32,(2,2,2)),c(32,48,(2,1,1)));s.o=nn.Sequential(nn.Dropout(.4),nn.Linear(48*4*5*5,48),nn.ReLU(),nn.Dropout(.3),nn.Linear(48,3))
    def forward(s,x):return s.o(s.f(x).flatten(1))

def vary(x,rng):
    n=len(x);out=x.clone()
    for i in range(n):
        dx,dy,dt=rng.integers(-3,4),rng.integers(-3,4),rng.integers(-2,3);out[i]=torch.roll(out[i],(int(dt),int(dy),int(dx)),(1,2,3))
        if rng.random()<.5:out[i]=out[i].flip(3)
        out[i]*=float(rng.uniform(.75,1.25));out[i,:3]+=float(rng.uniform(-.3,.3))
        if rng.random()<.3:out[i]=out[i].mean(0,keepdim=True)*.5+out[i]*.5
    return out

def train(X,y,seed,steps=260,dev='mps'):
    torch.manual_seed(seed);rng=np.random.default_rng(seed);m=Net().to(dev);o=torch.optim.AdamW(m.parameters(),1.5e-3,weight_decay=.03);s=torch.optim.lr_scheduler.OneCycleLR(o,3e-3,total_steps=steps)
    groups=[np.where(y==k)[0] for k in range(3)];w=torch.tensor([1.,1.,1.]).to(dev);X=torch.from_numpy(X)
    for _ in range(steps):
        i=np.concatenate([rng.choice(g,n) for g,n in zip(groups,(14,12,6)) if len(g)]);b=vary(X[i],rng).to(dev);l=nn.functional.cross_entropy(m(b),torch.from_numpy(y[i]).to(dev),w,label_smoothing=.05);o.zero_grad();l.backward();o.step();s.step()
    return m.eval()

def predict(ms,X,dev='mps'):
    with torch.no_grad():return np.mean([torch.cat([m(torch.from_numpy(X[a:a+64]).to(dev)).softmax(1).cpu() for a in range(0,len(X),64)]).numpy() for m in ms],0)

def clips(g,times):
    d=count.BASE/g;rows=np.load(d/'rows.npy');cap=cv2.VideoCapture(str(d/'rim.mp4'));return np.stack([clip(cap,rows,t) for t in times])

def labelled():
    L=json.loads((HERE/'labels.json').read_text());q=[(g,x['t'],LAB.index(x['label'])) for g,v in L.items() for x in v if x['label']!='U']
    return np.concatenate([clips(g,[t for h,t,_ in q if h==g]) for g in L]),np.array([y for *_,y in q]),np.array([g for g,*_ in q]),[t for _,t,_ in q],list(L)

def paths(folder,p=count.P):
    """Every ball path that comes near the rim: when, and which end of the court."""
    rows=np.load(folder/'rows.npy');fr=rows[:,0].astype(int);out=[]
    with np.load(folder/'ball.npz') as z:b=z['blobs']
    for k in count.tracks(b,fr):
        x,y=k[:,1],k[:,2];d=np.hypot(x,y+.15);j=int(d.argmin())
        if (y<p['above']).any() and d[j]<p['near'] and np.hypot(np.ptp(x),np.ptp(y))>p['travel']:out.append((k[j,0]/25,rows[np.searchsorted(fr,k[0,0]),1]<960))
    return sorted(out)

def judge(ms,g,out):
    h=paths(count.BASE/g);np.savez(out/f'{g}.npz',ht=[a for a,_ in h],left=[b for _,b in h],hp=predict(ms,clips(g,[a for a,_ in h])))

if __name__=='__main__':                                       # net_model.py OUT GAME: teach on the other games, judge GAME. GAME "all" teaches on all four.
    out,k=Path(sys.argv[1]),sys.argv[2];out.mkdir(parents=True,exist_ok=True);X,y,g,ts,_=labelled();i=g!=k
    ms=[train(X[i],y[i],s) for s in range(3)];torch.save([{a:b.cpu() for a,b in m.state_dict().items()} for m in ms],out/f'without-{k}.pt')
    if k!='all':
        judge(ms,k,out);q=dict(np.load(out/f'{k}.npz'));np.savez(out/f'{k}.npz',**q,p=predict(ms,X[~i]),y=y[~i],t=np.array(ts)[~i])
