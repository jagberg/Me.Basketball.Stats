"""Exp-254. Ten-stat score (unchanged scorer) for the app joined with the judge. usage: ten.py K
Rows marked ORACLE borrow answers from the references to show where points are lost. They are diagnosis only, never a result."""
import json,re,sys
from pathlib import Path
H=Path(__file__).resolve().parent;K=int(sys.argv[1]);sys.path[:0]=[str(H)]
import join251 as j
ev=j.F.runs.fs.ev;G='NDSQ'
def app(g):
    if K==0:p={'N':'full-maccabi/run233-N','D':'full-maccabi/run233-D','S':'ruzzty/run163-S','Q':'ruzzty/run163-Q'}[g];d=Path.home()/'Movies/GloryLeague/Development'/p
    else:d=Path(re.findall(r'^New output (.*)$',(H.parent/f'frame-shift/logs/base-k{K}-{g}.log').read_text(),re.M)[0])
    return[dict(p,t=p['t']-K/25)for p in ev.scorer.predictions(json.loads((d/'analysis.json').read_text()))]
def near(t,rows,kinds,tol=1.5):
    r=[(abs(t-x['t']),i)for i,x in enumerate(rows)if x['kind']in kinds];return rows[min(r)[1]]if r and min(r)[0]<=tol else None
SHOT=('fga','ft');REB=('oreb','dreb')
def when(g,e):return e['rim']if g in'ND'and e['kind']in SHOT and e.get('rim')is not None else e['t']
def shots(g,A,attr=None):
    """Joined shots with the app's own make/value; attr(g,t,ft) fills the rest."""
    out=[]
    for t,ft,src in j.join(g):
        a=near(t,A,SHOT);d=dict(t=t,kind='ft'if ft else'fga',made=a and a.get('made'),value=a and a.get('value'))
        out.append(attr(g,d,src)if attr else d)
    return out
def boards(g,A,cut=80):
    old=[p for p in A if p['kind']in REB];new=[]
    for r in sorted((r for r in j.reb if r['game']==g),key=lambda r:-r['reb']):
        if r['reb']>=cut and r['side']in('off','def')and all(abs(r['t']-p['t'])>1.5 for p in old+new):new.append(dict(t=r['t'],kind={'off':'oreb','def':'dreb'}[r['side']]))
    return old+new
def oracle(g,d,src):
    T=[dict(e,t=when(g,e))for e in ev.rows(g)[0]['events']];e=near(d['t'],T,SHOT);return dict(d,kind=e['kind'],made=e['made'],value=e.get('value'))if e else d
def truth(g,kinds):return[dict(t=when(g,e),kind=e['kind'],made=e.get('made'),value=e.get('value'))for e in ev.rows(g)[0]['events']if e['kind']in kinds]
def score(name,f,show=True):
    R={g:ev.scorer.score_game(ev.rows(g)[0],f(g),ev.scorer.GAMES[g][3])for g in G};tot=ev.scorer.total(R)
    print(f"k={K} {name:44} {sum(tot.values()):5.2f}",{g:sum(R[g][s]['status'].startswith('correct')for s in ev.scorer.STATS)for g in G},'lost',{s:''.join(g for g in G if not R[g][s]['status'].startswith('correct'))for s in ev.scorer.STATS if any(not R[g][s]['status'].startswith('correct')for g in G)});return R
if __name__=='__main__':
    A={g:app(g)for g in G};rest=lambda g,*k:[p for p in A[g]if p['kind']not in k]
    score('app alone',lambda g:A[g])
    if K>=2:
        score('+ judge shots, details unknown',lambda g:rest(g,*SHOT)+shots(g,A[g]))
        score('+ judge shots, ORACLE details',lambda g:rest(g,*SHOT)+shots(g,A[g],oracle))
    if K>=3:
        J=lambda g:shots(g,A[g],oracle)+boards(g,A[g]);score('+ judge rebounds, ORACLE shot details',lambda g:rest(g,*SHOT,*REB)+J(g))
        score('... and ORACLE tov/stl/blk',lambda g:J(g)+truth(g,('tov','stl','blk')))
        score('ORACLE shots, judge rebounds, app rest',lambda g:rest(g,*SHOT,*REB)+truth(g,SHOT)+boards(g,A[g]))
        score('ORACLE all shots and boards, app rest',lambda g:rest(g,*SHOT,*REB)+truth(g,SHOT+REB))
