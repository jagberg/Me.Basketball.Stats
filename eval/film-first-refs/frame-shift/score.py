"""Score one build on shifted films. usage: score.py K N=folder D=folder S=folder Q=folder (any subset)
K=0 with the saved folders reproduces the saved result."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'camera-run'))
import score_fresh as sf
ev=sf.ev
KEYS=('n','extra','wrong','missed')


def game(g,k,folder):
    d=json.loads((folder/'analysis.json').read_text())
    pred=[dict(p,t=p['t']-k/25)for p in ev.scorer.predictions(d)]
    lab,_=ev.rows(g)
    r=ev.scorer.score_game(lab,pred,ev.scorer.GAMES[g][3])
    n={s:{q:r[s][q]for q in KEYS}for s in ('fg%','ft%','oreb','dreb','tov','ast','stl','blk')}
    cells=[s for s in ev.scorer.STATS if r[s]['status'].startswith('correct')]
    return r,n,cells,r['_seen']['credits_on_bench'],len(pred)


if __name__=='__main__':
    k=int(sys.argv[1]);games={};tot=dict.fromkeys(KEYS,0)
    for a in sys.argv[2:]:
        g,_,folder=a.partition('=')
        games[g],n,cells,bench,credits=game(g,k,Path(folder).expanduser())
        c={q:sum(v[q]for v in n.values())for q in KEYS}
        for q in KEYS:tot[q]+=c[q]
        print(f"{g} credits {credits:2} true {c['n']:2} matched {c['n']-c['missed']:2} wrong-detail {c['wrong']} missed {c['missed']} extra {c['extra']} bench {bench} cells {len(cells)}/10",
              {s:v for s,v in n.items()if v['extra']or v['wrong']or v['missed']})
    m=tot['n']-tot['missed'];ok=m-tot['wrong'];p=m+tot['extra']
    print(f"ALL true {tot['n']} correct {ok} recall {ok/tot['n']:.3f} precision {ok/max(1,p):.3f} F1 {2*ok/(tot['n']+p):.3f}")
    if len(games)==4:print('stats score',sum(ev.scorer.total(games).values()))
