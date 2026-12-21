"""Measure baseline outputs with fresh reduced proposals and absent games."""
import sys
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from score import counts
from match import paired
from experiment import learn,apply,data,np

def remap(pred,map_ids):
    out=np.zeros(len(map_ids),bool)
    ok=map_ids>=0
    out[ok]=pred[map_ids[ok]]
    return out

def cluster(mask,fields):
    t=np.unique(np.rint(fields[mask,0]/25).astype(int))
    multiplicity=np.searchsorted(t,t+15,side='right')-np.searchsorted(t,t-15)
    return np.array([mask.sum(),len(t),(multiplicity>=5).sum()])

if __name__=='__main__':
    assert __debug__
    assert cluster(np.ones(7,bool),np.array([[0],[0],[25],[50],[75],[100],[2500]])).tolist()==[7,6,5]
    assert remap(np.array([True,False]),np.array([1,-1,0])).tolist()==[False,False,True]
    for g in (0,1):
        links=paired(g)
        for mode in ('native','low','mixed'):
            model=learn(1-g,mode)
            for key in ['r'+'sq'[g],*sys.argv[1:]]:
                d=data(key)
                tree,cnn=apply(model,d)
                for name,raw,cut in [('tree',tree,.80),('cnn',cnn,.95)]:
                    answer=[]
                    for v in raw.T:
                        mask=v>=cut
                        answer.append(counts(g,remap(mask,links)) if key.startswith('r') else cluster(mask,d['fields']))
                    print(g,mode,key,name,*answer,flush=True)
