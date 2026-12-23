"""Exp-260b, development, written after seeing exp-260 at both shifts: pooled credits go through the unchanged joining rules of exp-251 (veto, free throws, fouled shot). usage: combo2.py K [REMOVE_PHASE]"""
import json,subprocess,sys
from pathlib import Path
K=int(sys.argv[1]);PH=tuple(k for k in(1,2,3,4)if k!=int((sys.argv+['0'])[2]if len(sys.argv)>2 else 0))
U=json.loads(subprocess.run([sys.executable,'-B','-c',f"import json,phase as p;print(json.dumps({{g:p.pool({PH},g,1)for g in 'NDSQ'}}))"],capture_output=True,text=True,check=True).stdout.splitlines()[-1])
sys.argv=['x',str(K)]
import details as d
t=d.t;A={int(k):v for k,v in json.loads(Path(f'out/two-answers/{K}.json').read_text()).items()};key=json.loads(Path(f'out/two-{K}-key.json').read_text())
for g in t.G:t.j.cred[g,K]=U[g]
t.j.own=t.j.own+t.j.new
far=lambda p,Q:all(abs(p['t']-q['t'])>1.5 for q in Q)
def boards(g):
    B=[p for p in U[g]if p['kind']in t.REB]
    return B+[dict(t=r['t'],kind='oreb'if A[r['n']]['side']=='off'else'dreb')for r in key if r['game']==g and A[r['n']]['reb']>=80 and A[r['n']]['side']in('off','def')and far(r,B)]
f=lambda g:[p for p in U[g]if p['kind']not in t.SHOT+t.REB]+t.shots(g,U[g],d.look('app'))+boards(g)
t.score(f'phases {PH}: union',lambda g:U[g]);t.score(f'phases {PH}: union through the rules',f)
for g in t.G:
    P=f(g);T=[dict(t=t.when(g,e),kind=e['kind'],made=e.get('made'))for e in t.ev.rows(g)[0]['events']];fam=lambda k:t.SHOT if k in t.SHOT else(k,)
    print(g,'missed',[(e['kind'],round(e['t'],1))for e in T if not t.near(e['t'],P,fam(e['kind']))],'extra',[(p['kind'],round(p['t'],1))for p in P if not t.near(p['t'],T,fam(p['kind']))],'wrong result',[round(e['t'],1)for e in T if e['kind']in t.SHOT and(q:=t.near(e['t'],P,t.SHOT))and(q['made']!=e['made']or q['kind']!=e['kind'])])
