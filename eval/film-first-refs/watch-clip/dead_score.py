"""Exp-273. usage: dead_score.py ANSWERS.json... (later files are second reads, averaged)"""
import json,sys
import numpy as np
F=[{int(k):v for k,v in json.load(open(a)).items()}for a in sys.argv[1:]];K=json.load(open('out/dead-key.json'));sys.argv=['x','0']
import ten as t
m=lambda x:f"{int(x//60)}:{x%60:05.2f}";D={r['n']:[f[r['n']]for f in F if r['n']in f]for r in K};s=lambda r:float(np.mean([a['dead']for a in D[r['n']]]))
for r in sorted(K,key=lambda r:-s(r)):
    T=[dict(e,t=t.when(r['game'],e))for e in t.ev.rows(r['game'])[0]['events']];e=t.near(r['t'],T,('fga',));a=D[r['n']][0]
    if s(r)>=15 or not e:print(r['n'],r['game'],m(r['t']),'in refs'if e else'NOT IN REFS','dead',[x['dead']for x in D[r['n']]],'foulshot',a['foulshot'],a['after'],'|',a['official'][:70],'|',a['why'][:130])
print('plays',len(K),'read',sum(bool(D[r['n']])for r in K),'second look at',[r['n']for r in K if s(r)>=30])
for c in(60,40,50,70,80):
    X={(r['game'],r['t'])for r in K if s(r)>=c};t.score(f'saved app, dead ball at {c}'+(''if c==60 else' (not the rule)'),lambda g:[p for p in t.app(g)if(g,p['t'])not in X])
t.score('saved app',t.app)
