"""Counterfactual upstream decision replay. Does not render or overwrite the input runs."""
import sys,json
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from team_side import measure
sys.path.insert(0,str(P.parents[1]/'route-720'))
import direction
fusion=direction.fusion

def independent(base):
    result=measure(base.parent)['red']
    player=direction.proposal_votes(base)
    side=result['first']
    if side and any(v!=side for v in player):side=None
    return side,player,result

def compare(folder):
    base=folder/'proxy.mp4'
    choice,player,stats=independent(base)
    original=direction.tally(player)
    print(folder.name,original,player,choice,stats,flush=True)
    if original is not None or choice is None:return
    fusion.render=lambda *args,**kw:None
    fusion.direction=direction.direction
    direction._side=choice
    calls,trace=fusion.process(base)
    print('proposed',[(r['t'],r['type'],r['made'],r['source']) for r in calls],flush=True)
    (P/f'side-{folder.name}.json').write_text(json.dumps(dict(calls=calls,trace=trace)))

if __name__=='__main__':
    for key in sys.argv[1:]:
        assert key in ('run163-S','run163-Q') or key.startswith('research-20261221T')
        assert Path(key).name==key
        compare(Path.home()/'Movies/GloryLeague/Development/ruzzty'/key)
