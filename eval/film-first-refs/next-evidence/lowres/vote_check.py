"""No writes to the worker directories, evaluate fallback differences only."""
import sys,json
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from rim_vote import direction,fusion,install
from outcomes import ev,HOME,read
from repeat_ft import revise
direction.install()
fusion.render=lambda *args,**kw:None
install()
for k in ['rs','rq','j2','j9','S','Q']:
    folder=HOME/f'run163-{k}' if len(k)==1 else Path((P/f'fresh-{k}-paired.log').read_text().splitlines()[0].split()[1])
    assert folder.parent==HOME
    base=folder/'proxy.mp4'
    prior=read(folder/'proxy.fusion.json')['events']
    new,trace=fusion.process(base)
    revise(folder,new)
    changed=[e for e in new if e not in prior]
    print(k,[(r['t'],r.get('made'),r.get('source')) for r in changed],flush=True)
    assert all(e in new for e in prior if e['made'] is not None)
    if k[-1].upper() in ('S','Q'):
        for runs in [prior,new]:
            score=ev.legacy.check_releases(k[-1].upper(),dict(events=runs))
            print(k,score['all']['x'],score['false_on_negative']['x'],score['unmatched_calls'],flush=True)
    (P/f'vote-{k}.json').write_text(json.dumps(dict(events=new,trace=trace)))
