"""Post-processing only, compare locked identity variants without reading reviews."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from body import run,signal,np
from experiment import data,weak,models

def tree(i,k):
    ok,y=weak(i)
    reader=dict(models())['trees'].fit(data('sq'[i])['digits'][ok,0],y[ok])
    d=data(k)
    p=reader.predict_proba(d['digits'][:,0])[:,1]
    return (p>=.80)&d['kit'][:,0]

if __name__=='__main__':
    prefix=sys.argv[1]
    for k in sys.argv[2:]:
        ids={'rs':[1],'rq':[0]}.get(k,[0,1])
        scores=[]
        for i in ids:
            name=f'{prefix}{i}'
            p=signal(prefix,i,k)
            run(k,name,p)
            run(k,name+'tree',p*tree(i,k))
            scores.append(p)
        if len(ids)==2:run(k,prefix+'both',np.minimum(*scores))
