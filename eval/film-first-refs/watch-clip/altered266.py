"""Exp-266. Altered k=3 copy as a fifth look. A game whose run failed adds no look. usage: altered266.py"""
import json,re
from pathlib import Path
import phase as f
t=f.t;A={}
for g in t.G:
    d=re.findall(r'^New output (.*)$',Path(f'../frame-shift/logs/altered/copy3-{g}.log').read_text(),re.M);p=Path(d[0])/'analysis.json'if d else None
    if p and p.exists():A[g]=[dict(x,t=x['t']-3/25)for x in t.ev.scorer.predictions(json.loads(p.read_text()))]
print('finished',sorted(A));f.R[5]={g:A.get(g,[])for g in t.G};t.K='-'
fam=lambda p:'shot'if p['kind']in t.SHOT else'reb'if p['kind']in t.REB else p['kind']
for g in A:
    a,b=f.R[3][g],A[g];un=lambda x,y:[(p['kind'],round(p['t'],1))for p in x if not any(fam(p)==fam(q)and abs(p['t']-q['t'])<=1.5 for q in y)];print(g,'plain',len(a),'altered',len(b),'only plain',un(a,b),'only altered',un(b,a))
t.score('plain k=3',lambda g:f.R[3][g]);t.score('altered k=3 (failed game: plain)',lambda g:A.get(g,f.R[3][g]))
for n in(1,2,3):t.score(f'phases 1-4 need {n}',lambda g:f.pool((1,2,3,4),g,n));t.score(f'  + altered need {n}',lambda g:f.pool((1,2,3,4)+((5,)if g in A else()),g,n))
