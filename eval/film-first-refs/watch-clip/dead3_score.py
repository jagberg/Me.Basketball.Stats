"""Exp-274. usage: dead3_score.py R1.json R2.json"""
import json,sys
F=[{int(k):v for k,v in json.load(open(a)).items()}for a in sys.argv[1:3]];K=json.load(open('out/dead3-key.json'));sys.argv=['x','0']
import ten as t
X=set();m=lambda x:f"{int(x//60)}:{x%60:05.2f}"
for r in sorted(K,key=lambda r:-sum(f[r['n']]['dead']for f in F)):
    d=[f[r['n']]['dead']for f in F];T=[dict(e,t=t.when(r['game'],e))for e in t.ev.rows(r['game'])[0]['events']]
    if sum(d)/2>=60:X.add((r['game'],r['t']))
    print(r['game'],m(r['t']),'in refs'if t.near(r['t'],T,('fga',))else'RULED NO SHOT',d,'|',F[0][r['n']]['why'][:110],'|',F[1][r['n']]['why'][:110])
t.score('repeat alone, cut-off 60',lambda g:[p for p in t.app(g)if(g,p['t'])not in X])
