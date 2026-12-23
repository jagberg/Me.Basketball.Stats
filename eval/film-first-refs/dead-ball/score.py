"""Exp-275. Score the four saved runs with the check applied. usage: score.py RESULTS_DIR (g1.json to g4.json)"""
import json,os,sys
from pathlib import Path
D=Path(sys.argv[1]).resolve();os.chdir(Path(__file__).resolve().parent.parent/'watch-clip');sys.path.insert(0,'.');sys.argv=['x','0']
import ten as t
R={g:json.loads((D/f'g{i}.json').read_text())for i,g in enumerate(t.G,1)}
assert not any(r['waiting']for r in R.values()),'second reads missing'
def full(g):return[p for p in t.app(g)if not(p['kind']=='fga'and any(abs(p['t']-x['t'])<.01 for x in R[g]['not_counted']))]
for g in t.G:
    gone=[p['t']for p in t.app(g)if p not in full(g)];real=[x for x in gone if t.near(x,t.truth(g,('fga',)),('fga',))];print(g,'not counted',R[g]['not_counted'],'of which in the references',real)
t.score('saved app',t.app);t.score('with the packaged check',full)
