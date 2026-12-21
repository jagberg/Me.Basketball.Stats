"""Compare locked model outputs, separating proposal absence and unreadable crops."""
import sys,json
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from score import patches,counts,np
from stress import cluster,remap
from match import paired

def read(prefix,i,k):
    with np.load(P/f'{prefix}-{i}-{k}.npz') as d:
        raw=d['raw']
        assert raw.shape[0]==3 and raw.shape[-1]==2 and np.isfinite(raw).all()
        scores=np.median(raw,axis=0)
        cfg=json.loads((P/(f'ranking-{i}.json' if prefix=='adapt' else f'reject-rank-{i}.json')).read_text())[0]
        selected=scores[:,cfg['pool']]>=cfg['cut']
        assert np.array_equal(selected,d['calls'])
        return selected,scores

def score(prefix,i):
    g=1-i
    key='sq'[g]
    link=paired(g)
    judgments={}
    for k in (key,key+'l','r'+key,'a'):
        decisions,scores=read(prefix,i,k)
        with np.load(P/f'features-{k}.npz') as d:
            assert not decisions[~d['kit'][:,0]].any()
            fields=d['fields']
        def measure(x):
            if k=='a':return cluster(x,fields).tolist()
            return counts(g,remap(x,link) if k.startswith('r') else x).tolist()
        judgments[k]={'selected':measure(decisions)}
        for j in (0,1):
            for cut in (.8,.95):
                judgments[k][f'{j}-{cut}']=measure(scores[:,j]>=cut)
        print(prefix,i,k,judgments[k]['selected'],flush=True)
    return judgments

if __name__=='__main__':
    assert __debug__
    for prefix in sys.argv[1:]:
        report=[score(prefix,i) for i in range(2)]
        (P/f'scored-{prefix}.json').write_text(json.dumps(report,indent=2))
