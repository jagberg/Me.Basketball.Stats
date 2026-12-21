"""Export local models as arrays without serialising Python objects."""
import sys
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from select_model import finalists,np
from experiment import weak,models,data
from recognize import restore

for i in (0,1):
    choice,nets=finalists(i)
    mask,y=weak(i)
    model=dict(models())['trees'].fit(data('sq'[i])['digits'][mask,0],y[mask])
    values={'pool':choice['pool'],'cut':choice['cut']}
    for j,net in enumerate([restore(),*nets]):
        values.update({f'{j}-{k}':v.numpy() for k,v in net.state_dict().items()})
    for j,est in enumerate(model.estimators_):
        t=est.tree_
        values[f'tree{j}']=np.column_stack([t.children_left,t.children_right,t.feature,t.threshold,
                                            t.value[:,0,1]/t.value[:,0].sum(1)])
    dest=P/f'weights-{i}.npz'
    with dest.open('xb') as f:np.savez(f,**values)
    print(i,dest.stat().st_size,flush=True)
