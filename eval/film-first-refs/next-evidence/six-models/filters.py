from pathlib import Path
import numpy as np,json,hashlib,sys
from collections import Counter
P=Path(__file__).resolve().parent
R=P.parents[1]/'read-42'
order=json.loads((R/'order.json').read_bytes())['order']
marks=(R/'marks.txt').read_text().strip()
for g in (0,1):
    src=Path.home()/f'Movies/GloryLeague/Development/ruzzty/numbers194/pred-{g}.npz'
    assert hashlib.file_digest(src.open('rb'),'sha256').hexdigest()in (R/f'held-{g}.log').read_text()
    with np.load(src,allow_pickle=False)as z:
        mask=(z['score'][:,1]>=.95)&(z['kit'][:,-1]>0)
    rows=json.loads((P/f'jerseys{g}.json').read_bytes())
    counts={}
    for t in (0,.1,.3,.5):
        c=Counter()
        for key,r in rows.items():
            i=int(key);game,j,_=order[i];assert g==game
            if mask[j]and (not t or (r['box'] and r['box'][0]>=t)):c[marks[i]]+=1
        counts[t]=[c['W'],sum(c.values())-c['W']-c['U'],c['U']]
    assert counts[0]==[[25,0,2],[13,12,4]][g]
    print(g,counts)
