"""Measure recipient stability across two views, without film references."""
from pathlib import Path
import json,sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from escape import a,mirror,direct,shifted
from venue_test import native,choose,build,bodies,ball_series

def run(g):
    rows=[]
    for i,path in enumerate(ball_series(g)):
        original=a.zipped(a.C/'observations/venue'/g/f'{i:03}.json.gz')
        start,stop=(original['meta'][k]for k in ('start','stop'))
        rev=a.zipped(P/'numeric'/g/f'{i:03}.json.gz')
        assert rev['meta']['start']==start and rev['meta']['end']==stop
        orig=build([(start+j,bodies(v))for j,v in enumerate(original['rows'])])
        flip=build([(start+j,bodies(v))for j,(balls,v)in enumerate(rev['rows'])])
        b=native(g,i,start)if g in 'WA'else direct(g,i,'wide',start,stop)
        m=mirror(g,i)
        p=choose(orig,b)[1]
        r={'i':i,'onset':p['frame']if p else None}
        for k,seq,ball in [('ball',orig,m),('pose',flip,b),('both',flip,m),('early',flip,shifted(m,-8)),('late',flip,shifted(m,8))]:
            v=choose(seq,ball)[1]
            r[k]=[v['frame']if v else None,a.agree(p,v)]
        rows.append(r)
    prior=a.read(a.P/f'{g}-dual.json')
    assert all(r['onset']==v['rf'][0][1]for r,v in zip(rows,prior,strict=True))
    print(g,len(rows),sum(r['onset']is not None for r in rows),*[(k,sum(r[k][0]is not None for r in rows),sum(r[k][1]for r in rows))for k in ('ball','pose','both','early','late')])
    (P/(g+'-check.json')).write_text(json.dumps(rows,separators=(',',':')))
if __name__=='__main__':
    for game in sys.argv[1]:run(game)
