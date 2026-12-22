import sys,json;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from slack import RUNS,S,ev,out
from itertools import combinations
for g in 'QS':
    try:RUNS[g,1]=out(1,g,'base')
    except Exception:pass
truth={g:[(e['t'],e['kind']) for e in ev.rows(g)[0]['events'] if e['kind']in('fga','ft')] for g in 'QS'}
P={}
for (g,k),p in RUNS.items():
    f=p/'proxy.proposals.json'
    if f.exists():P[g,k]=[q['t']-k/25 for q in json.loads(f.read_text())]
for g in 'QS':
    ks=sorted(k for a,k in P if a==g and k)
    for n in range(1,len(ks)+1):
        for c in combinations(ks,n):
            t=sorted(x for k in c for x in P[g,k]);m=[]
            for x in t:
                if not m or x-m[-1]>.8:m.append(x)
            miss=[v for v,_ in truth[g] if not any(abs(u-v)<=1 for u in m)]
            print(g,c,f'{len(truth[g])-len(miss)}/{len(truth[g])} of {len(m)}','missing',miss)
