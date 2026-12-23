"""Exp-260. usage: combo.py K"""
import json,subprocess,sys
from pathlib import Path
K=int(sys.argv[1])
U=json.loads(subprocess.run([sys.executable,'-B','-c',"import json,phase as p;print(json.dumps({g:p.pool((1,2,3,4),g,1)for g in 'NDSQ'}))"],capture_output=True,text=True,check=True).stdout.splitlines()[-1])
import details as d
t=d.t;A={int(k):v for k,v in json.loads(Path(f'out/two-answers/{K}.json').read_text()).items()};key=json.loads(Path(f'out/two-{K}-key.json').read_text())
def far(p,Q):return all(abs(p['t']-q['t'])>1.5 for q in Q)
def shots(g):
    J=t.shots(g,U[g],d.look('app'));return J+[p for p in U[g]if p['kind']in t.SHOT and far(p,J)]
def boards(g):
    B=[p for p in U[g]if p['kind']in t.REB]
    return B+[dict(t=r['t'],kind='oreb'if A[r['n']]['side']=='off'else'dreb')for r in key if r['game']==g and A[r['n']]['reb']>=80 and A[r['n']]['side']in('off','def')and far(r,B)]
rest=lambda g:[p for p in U[g]if p['kind']not in t.SHOT+t.REB]
R=t.score('union of app phases',lambda g:U[g]);t.score('union + judge shots',lambda g:rest(g)+[p for p in U[g]if p['kind']in t.REB]+shots(g));t.score('union + judge shots + two-look rebounds',lambda g:rest(g)+shots(g)+boards(g))
f=lambda g:rest(g)+shots(g)+boards(g)
for g in t.G:
    P=f(g);T=[dict(t=t.when(g,e),kind=e['kind'],made=e.get('made'),value=e.get('value'))for e in t.ev.rows(g)[0]['events']];fam=lambda k:t.SHOT if k in t.SHOT else(k,)
    print(g,'missed',[(e['kind'],round(e['t'],1))for e in T if not t.near(e['t'],P,fam(e['kind']))],'extra',[(p['kind'],round(p['t'],1))for p in P if not t.near(p['t'],T,fam(p['kind']))],'wrong result',[round(e['t'],1)for e in T if e['kind']in t.SHOT and(q:=t.near(e['t'],P,t.SHOT))and(q['made']!=e['made']or q['kind']!=e['kind'])])
