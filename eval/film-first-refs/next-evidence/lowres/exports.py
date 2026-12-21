"""Recheck saved local exports using the preexisting July scorer after execution."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
F=P.parents[1]
sys.path.insert(0,str(F/'july-sheet-audit'))
from freeze_outputs import assess
from inputs import read,HOME,GAMES
from review import score
from collections import Counter

def verify(log):
    lines=log.read_text().splitlines()
    if not any('Verified exports' in line for line in lines):return None
    folder=Path(next(line for line in lines if line.startswith('Fresh ')).split()[1])
    assert folder.parent==HOME
    b=read(folder/'baseline-benchmark.json')
    film=Path(b['source'])
    assert film.parent in [HOME/'film-720-control',HOME/'film-1080-from-720']
    game={'2026-07-02':'R','2026-07-09':'W','2026-10-08':'S','2026-10-22':'Q'}[film.name[:10]]
    n={'S':78625,'Q':83075,'R':81101,'W':84825}[game]
    physical=assess(folder,film,n)
    wall=float(next(r for r in lines if ' real ' in r and ' user ' in r).split()[0])
    assert wall>=b['wall_seconds']
    result=dict(folder=folder.name,game=game,wall=wall,worker=b['wall_seconds'],
                peak=b['peak_worker_rss_bytes_macos'],linked=len(read(folder/'proxy.linked.json')),
                action_counts=physical['status'],credited=read(folder/'analysis.json')['credited'])
    if game in GAMES:
        ref=read(F/'july-transfer-42/comparison.json')['totals'][game]['sources']
        result['sheet']={src:score(dict(status='complete',physical=physical),r['values']) for src,r in ref.items()}
        print(game,result['sheet']['workbook']['measures'])
    print(log.name,game,wall,result['linked'],result['credited'],result['action_counts'])
    return result
if __name__=='__main__':
    assert __debug__
    outputs={log.stem:verify(log) for log in sorted(P.glob('fresh-*.log'))}
    (P/'exports.json').write_text(json.dumps(outputs,indent=2))
