"""Name #35's kit from his knee sleeves, or 'unsure'. Usage: choose.py RUN..."""
import sys
from pathlib import Path
import numpy as np
from measure import load

def votes(f,sleeve):
    # Only one player wears sleeves, so several in one picture point to blue shorts.
    n=np.bincount(f[sleeve])
    return int((n==1).sum()),int((n>1).sum())

def choose(f,blue,light,dark,least=60):
    v={k:votes(f,m&(blue>=.65)) for k,m in (('light',light),('dark',dark))}
    net={k:a-b for k,(a,b) in v.items()}
    best,other=sorted(net,key=net.get,reverse=True)
    one,many=v[best]
    sure=net[best]>=least and net[best]>=2*max(net[other],0) and many<=.25*one
    return (best if sure else 'unsure'),v

if __name__=='__main__':
    for run in sys.argv[1:]:
        t,blue,light,dark,_=load(run);f=np.round(t*5).astype(int);part=f*6//(f.max()+1)
        full=choose(f,blue,light,dark)
        sixths=[choose(f[m],blue[m],light[m],dark[m],20)[0] for m in (part==k for k in range(6))]
        print(Path(run).name[-10:],full,sixths)
