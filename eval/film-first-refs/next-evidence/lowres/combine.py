"""Use hard-negative training as an anchor check before appearance expansion."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from expand import extend,signal,tree,run,np

def test(k):
    for method in ('learned','either'):
        scores=[]
        for i in {'rs':[1],'rq':[0]}.get(k,[0,1]):
            p=signal('adapt',i,k)
            strict=signal('reject',i,k)>0
            if method=='either':strict|=tree(i,k)
            q=extend(k,p,strict,False)
            assert np.array_equal(q[strict],p[strict])
            run(k,method+str(i),q)
            scores.append(q)
        if len(scores)==2:run(k,method+'both',np.minimum(*scores))

if __name__=='__main__':
    for k in sys.argv[1:]:test(k)
