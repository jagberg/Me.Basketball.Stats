"""Exp-265 end to end: exp-262 fusion plus closer-look turnovers, steals and blocks. usage: fuse265.py ANSWERS_DIR"""
import json,sys
from pathlib import Path
D=Path(sys.argv[1]);sys.argv=['x','w263']
import fuse262 as f
t=f.t;key=json.loads(Path('out/closer-3-key.json').read_text());A={}
for q in sorted(D.glob('*.json')):A.update({int(k):v for k,v in json.loads(q.read_text()).items()})
assert set(A)=={r['n']for r in key};KD=('tov','stl','blk');m=lambda x:f"{int(x//60)}:{x%60:05.2f}"
def add(g,cut,base):
    out=[]
    for r in sorted((r for r in key if r['game']==g),key=lambda r:-max(A[r['n']][k]for k in KD)):
        k=max(KD,key=lambda k:A[r['n']][k])
        if A[r['n']][k]>=cut and all(p['kind']!=k or abs(p['t']-r['t'])>3 for p in base+out):out.append(dict(t=r['t'],kind=k))
    return out
if __name__=='__main__':
    pick={g:[f.best([x for x in t.G if x!=g],w)for w in('shot','reb')]for g in t.G}
    full={g:f.full(g,*pick[g])for g in t.G}
    for r in sorted(key,key=lambda r:-max(A[r['n']][k]for k in KD)):
        a=A[r['n']];e=t.near(r['t'],t.truth(r['game'],KD),KD,2.5)
        if max(a[k]for k in KD)>=30 or e:print(r['game'],m(r['t']),{k:a[k]for k in KD},'REAL '+e['kind']if e else'-','in pool'if any(p['kind']in KD and abs(p['t']-r['t'])<=3 for p in full[r['game']])else'',a['why'][:130])
    t.score('exp-262 rotated',lambda g:full[g])
    for c in(60,50,70,80,90):t.score(f'+ closer look at {c}'+(''if c==60 else' (not the rule)'),lambda g:full[g]+add(g,c,full[g]))
