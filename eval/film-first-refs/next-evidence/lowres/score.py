"""Review labels are loaded here, after prediction."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'number-transfer'))
from evaluate import review,REVIEWS,np

def patches(game):
    rows=[review(game,k) for k in REVIEWS]
    ids,y=[np.concatenate(z) for z in zip(*rows)]
    assert len(ids)==len(set(ids))==528
    return ids,y

def counts(game,pred):
    ids,y=patches(game)
    called=y[pred[ids]]
    return np.array([(called=='42').sum(),((called!='42')&(called!='U')).sum(),
                     (called=='U').sum(),(called=='15').sum()])

if __name__=='__main__':
    assert __debug__
    print('resolution training model pooling | Spars TP FP unclear 15 | Dolphins TP FP unclear 15')
    for level in ('','l'):
        for mode in ('native','low','mixed'):
            for name,limit in [('cnn',.95),('tree',.80)]:
                for j in range(2):
                    rows=[]
                    for game in range(2):
                        key='sq'[game]+level
                        with np.load(P/f'pred-{1-game}-{mode}-{key}.npz') as d:
                            rows.append(counts(game,d[name][:,j]>=limit))
                    print(level or 'native',mode,name,j,*rows)
                    if not level and mode=='native' and j==0:
                        assert np.array_equal(rows,[[47,1,3,0],[28,34,8,20]] if name=='cnn' else [[42,0,0,0],[12,0,0,0]])
