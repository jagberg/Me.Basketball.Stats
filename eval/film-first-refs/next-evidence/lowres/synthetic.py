"""Generate only procedural shirts, including confusable pairs."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[1]/'digit-pairs'))
from letters import synth,np

if __name__=='__main__':
    x,y=synth(48000,np.random.default_rng(213743))
    number=y[:,0]*10+y[:,1]
    assert (number==15).sum()>250 and (number==42).sum()>250
    with (P/'procedural.npz').open('xb') as f:np.savez(f,x=x,y=y)
    print(len(x),(number==15).sum(),(number==42).sum())
