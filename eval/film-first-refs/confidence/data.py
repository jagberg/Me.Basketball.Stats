"""Evidence plus answers for the 16 shifted runs and the four saved ones. Only this file and fit.py read answers."""
import pickle,re,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
H=Path(__file__).resolve().parent;F=H.parent;sys.path[:0]=[str(H),str(F),str(F/'watch-clip')]
def one(a):
    k,g=a;import evidence as e
    d=Path.home()/'Movies/GloryLeague/Development'/{'N':'full-maccabi/run233-N','D':'full-maccabi/run233-D','S':'ruzzty/run163-S','Q':'ruzzty/run163-Q'}[g]if k==0 else Path(re.findall(r'^New output (.*)$',(F/f'frame-shift/logs/base-k{k}-{g}.log').read_text(),re.M)[0])
    P,R=e.rows(d,g in'SQ');return a,([dict(p,t=p['t']-k/25)for p in P],[(t-k/25,q,x)for t,q,x in R])
if __name__=='__main__':
    with ProcessPoolExecutor(6)as p:D=dict(p.map(one,[(k,g)for k in range(5)for g in'NDSQ']))
    (H/'out').mkdir(exist_ok=True);(H/'out/data.pkl').write_bytes(pickle.dumps(D));print({a:(len(P),len(R))for a,(P,R)in D.items()})
