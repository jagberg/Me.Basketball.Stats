"""Replay the rule on saved links. Run: .venv/bin/python -I -B eval/film-first-refs/presence/check.py"""
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[2])]
import presence
HOME=Path.home()/'Movies/GloryLeague/Development/ruzzty'
SAVED={'Spars':('run163-S',True),'Dolphins':('run163-Q',True),
       'Spars 720p, number route':('research-20261221T175628Z-0e84d44e32',True),
       'Dolphins 720p, number route':('research-20261221T172413Z-09b26b449a',True),
       '2 July, number route':('research-20261221T160250Z-b5f5783ecd',True),
       '9 July, number route':('research-20261221T165412Z-f908318cfa',True),
       'Whatever':('research-20261219T203657Z-62e96f5beb',False),
       '3 September':('research-20261222T015749Z-181de220ea',False)}
presence.demo()
frozen=json.loads((HOME/SAVED['3 September'][0]/'analysis.json').read_text())['stats']
assert frozen==presence.STATS,'report shape differs from the frozen null stats'
for name,(run,there)in SAVED.items():
    value,n=presence.share([r['t']for r in json.loads((HOME/run/'proxy.linked.json').read_text())])
    print(f'{name:28} plays {there!s:5} long share {value:.3f} in {n} stretches')
    assert (value>=presence.SHARE)==there,name
print('Verified')
