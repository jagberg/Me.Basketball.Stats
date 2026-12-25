"""Sleeve rate by shirt colour over a saved run. Usage: measure.py RUN..."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
import numpy as np

def load(run):
    from fuse import knee
    w=Path(run)/'work'
    with np.load(w/'deep.npz') as d:boxes=d['boxes'];blue=knee(d['crops'])
    a=np.load(w/'looks.npy');f,_,conf,x,y,bw,h=boxes.T
    ok=(conf>.35)&(h>64)&(y+h>183)&(y+h<528)
    navy,red,green,cyan=a[:,:4].T
    light=ok&(cyan>.30)&(cyan>red*1.7)
    dark=ok&(navy>.43)&(red<.13)&(green<.24)&(cyan<.12)
    return f/25,blue,light,dark,boxes

if __name__=='__main__':
    for run in sys.argv[1:]:
        t,blue,light,dark,_=load(run)
        print(Path(run).name[-10:])
        for lo in (.4,.65,.9):
            r=[]
            for part in [t>=0]+[(t>=t.max()*k/6)&(t<=t.max()*(k+1)/6) for k in range(6)]:
                r.append('/'.join('%.1f'%(100*(blue[m&part]>=lo).mean()) if (m&part).sum()>50 else '-' for m in (light,dark)))
            print('  sleeve>=%.2f light/dark %%:'%lo,*r)
        print('  bodies',light.sum(),dark.sum())
