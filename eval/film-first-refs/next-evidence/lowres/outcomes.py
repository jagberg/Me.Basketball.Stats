"""Evaluate sealed predictions for October controls only."""
from pathlib import Path
import sys,json,csv
P=Path(__file__).resolve().parent
F=P.parents[1]
sys.path[:0]=[str(F/'camera-run'),str(F.parents[1]/'eval')]
from score_ruzzty import score_positions
from score_fresh import ev,read,HOME,digest
from collections import Counter

def measure(g,rows,oracle):
    day='2026-10-'+('08' if g=='S' else '22')
    def load(k):return read(F.parents[1]/'checks'/f'ruzzty-{k}.json')[day]
    seen=sum([load('positions'+s) for s in ('','-validation','-extra')],[])
    extra=load('spaced')
    assert len(set(t for t,_ in seen+extra))==len(seen+extra)==66
    tests=[score_positions(m,rows)['counts'] for m in (seen,extra)]
    bench=[p for p in oracle['presence'] if p['state']=='confirmed bench']
    ticks=[r['t'] for r in rows if any(p['start']<=r['t']<p['end'] for p in bench)]
    return dict(linked=len(rows),bench=len(ticks),seconds=sum(p['end']-p['start'] for p in bench),
                main=tests[0],spaced=tests[1])

def check(g,folder,oracle):
    benchmark=read(folder/'baseline-benchmark.json')
    assert benchmark['status']=='complete'
    report=read(folder/'analysis.json')
    for name in ['court.mp4','index.html','analysis.json','plays.csv']:
        assert (folder/name).stat().st_size
    with (folder/'plays.csv').open() as stream:
        assert len(list(csv.DictReader(stream)))==len(report['actions'])
    assert not report['credited'] or (folder/'highlights.mp4').stat().st_size>0
    legacy=ev.legacy.check_releases(g,report)
    pred=ev.scorer.predictions(report)
    result=ev.scorer.score_game(oracle,pred,ev.scorer.GAMES[g][3])
    stats=measure(g,read(folder/'proxy.linked.json'),oracle)
    stats.update(wall=benchmark['wall_seconds'],legacy=legacy,pred=pred,result=result,credited=report['credited'])
    return stats

def run(g):
    assert g in ('S','Q')
    k='r'+g.lower()
    lab,pin=ev.rows(g)
    assert pin==read(F/'timing-views/scores.json')['inputs'][g]['reference']
    old=HOME/('research-20261219T015127Z-'+('ae7087c712' if g=='S' else '04978b33b8'))
    result={'saved':check(g,old,lab)}
    for path in sorted(P.glob(f'links-*-{k}.json')):
        result[path.stem]=measure(g,read(path)['linked'],lab)
    for log in sorted(P.glob(f'fresh-{k}*.log')):
        lines=log.read_text().splitlines()
        if not any('Verified exports' in line for line in lines):continue
        folder=Path(next(line for line in lines if line.startswith('Fresh ')).split()[1])
        assert folder.parent==HOME
        result[log.stem]=check(g,folder,lab)
    (P/f'outcomes-{k}.json').write_text(json.dumps(result,indent=2))
    for key,v in result.items():
        print(g,key,v['linked'],v['bench'],v['seconds'],v['main']['correct'],v['spaced']['correct'],v['spaced']['wrong'],v['spaced']['false'])
        if 'legacy' in v:print(v['wall'],v['credited'],v['legacy']['all']['x'],v['legacy']['false_on_negative']['x'],str(v['result']['_seen'])[:160])
if __name__=='__main__':
    assert __debug__
    for g in 'SQ':run(g)
