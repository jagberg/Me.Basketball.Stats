"""Evaluate positions after identity predictions are closed."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
APP=P.parents[3]
sys.path[:0]=[str(APP/'eval'),str(APP)]
from score_ruzzty import score_positions

for k,day,folder in [('rs','08','ae7087c712'),('rq','22','04978b33b8')]:
    marks=[]
    for suffix in ('','-validation','-extra'):
        marks+=json.loads((APP/'checks'/f'ruzzty-positions{suffix}.json').read_text())['2026-10-'+day]
    assert len(set(t for t,_ in marks))==len(marks)==56
    saved=Path.home()/'Movies/GloryLeague/Development/ruzzty'/('research-20261219T015127Z-'+folder)/'proxy.linked.json'
    for path in [saved,*sorted(P.glob(f'links-*-{k}.json'))]:
        raw=json.loads(path.read_bytes())
        rows=raw if path==saved else raw['linked']
        report=score_positions(marks,rows)
        print(k,path.name,len(rows),report['counts'])
        (P/f'positions-{k}-{path.name}').write_text(json.dumps(report,indent=2))
