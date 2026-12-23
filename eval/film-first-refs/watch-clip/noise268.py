"""Exp-268. Noise copy of Dolphins k=3 as a fifth look. usage: noise268.py"""
import json,re
from pathlib import Path
import phase as f
t=f.t;t.K='-';d=re.findall(r'^New output (.*)$',Path('../frame-shift/logs/altered/noise3-Q.log').read_text(),re.M)[0]
f.R[5]={g:[]for g in t.G};f.R[5]['Q']=[dict(x,t=x['t']-3/25)for x in t.ev.scorer.predictions(json.loads((Path(d)/'analysis.json').read_text()))]
fam=lambda k:t.SHOT if k in t.SHOT else t.REB if k in t.REB else(k,);m=lambda x:f"{int(x//60)}:{x%60:05.2f}"
T=[dict(e,t=t.when('Q',e))for e in t.ev.rows('Q')[0]['events']];hit=lambda ks,e:any(t.near(e['t'],f.R[k]['Q'],fam(e['kind']))for k in ks)
print('credits',len(f.R[5]['Q']),'plain k=3',len(f.R[3]['Q']));print('new true plays',[(e['kind'],m(e['t']))for e in T if hit((5,),e)and not hit((1,2,3,4),e)],'missed by four',sum(not hit((1,2,3,4),e)for e in T));print('false',[(p['kind'],m(p['t']))for p in f.R[5]['Q']if not t.near(p['t'],T,fam(p['kind']))])
t.score('four phases',lambda g:f.pool((1,2,3,4),g,1));t.score('+ noise copy of Dolphins',lambda g:f.pool((1,2,3,4)+((5,)if g=='Q'else()),g,1))
