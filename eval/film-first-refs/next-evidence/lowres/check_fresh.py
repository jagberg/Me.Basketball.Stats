"""Verify local weights against frozen scores, with no live game access."""
import sys
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fresh import load,classify,np
from body import signal
from experiment import data
from link_trials import tree
for i,k in enumerate(('rq','rs')):
    bundle=load(i)
    p,q=classify(bundle,data(k))
    original=signal('adapt',i,k)
    control=tree(i,k)
    print(k,len(p),np.max(np.abs(p-original)),int((q!=control).sum()),flush=True)
    assert np.allclose(p,original,atol=.00002) and np.array_equal(q,control)
