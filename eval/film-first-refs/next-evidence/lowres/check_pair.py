"""Re-evaluate shot classes on saved events. Never rewrite existing reports."""
from pathlib import Path
import sys,json,copy
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from repeat_ft import revise
from outcomes import ev,read,HOME
for g in 'SQ':
    paths=[HOME/f'run163-{g}']
    for log in P.glob(f'fresh-r{g.lower()}*.log'):
        lines=log.read_text().splitlines()
        if any('Verified exports' in line for line in lines):
            paths.append(Path(next(line for line in lines if line.startswith('Fresh ')).split()[1]))
    for j,path in enumerate(paths):
        d=read(path/'analysis.json')
        original=copy.deepcopy(d['events'])
        before=ev.legacy.check_releases(g,d)
        changes=revise(path,d['events'])
        after=ev.legacy.check_releases(g,d)
        if j==0:
            assert not changes and original==d['events']
            assert after['all']['x']==12 and after['false_on_negative']['x']==0
        for a,b in zip(original,d['events'],strict=True):
            if a!=b:
                assert a['type']=='FG' and b['type']=='FT' and a['made']==b['made']
                assert set(k for k in a if a[k]!=b[k])=={'source','type'}
        print(g,path.name,len(changes),before['all']['x'],after['all']['x'],after['false_on_negative']['x'])
