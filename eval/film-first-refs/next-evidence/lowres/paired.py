"""Show changes on individual readable targets, including any losses hidden by net counts."""
import sys
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from score import patches,np
for g in (0,1):
    ids,y=patches(g)
    key='sq'[g]+'l'
    def call(mode,col):
        with np.load(P/f'pred-{1-g}-{mode}-{key}.npz') as z:return z['cnn'][ids,col]>=.95
    a,b=call('native',0),call('mixed',1)
    for k,group in [('42',y=='42'),('other',(y!='42')&(y!='U')),('unclear',y=='U')]:
        print(g,k,'both, lost, new',*(int((group&m).sum()) for m in (a&b,a&~b,b&~a)))
