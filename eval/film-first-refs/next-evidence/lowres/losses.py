"""After scoring only. Localize losses against existing October controls."""
from pathlib import Path
from collections import Counter
from math import dist
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from outcomes import ev,read,HOME
from score_ruzzty_experiment import pair

def audit(g,folder):
    def rows(name,root=folder):return read(root/f'proxy.{name}.json')
    native=HOME/f'run163-{g}'
    refs=ev.legacy.check_releases(g,dict(events=[]))['unanswered_or_wrong']
    calls=[e for e in read(native/'analysis.json')['events'] if e['type'] in ('FG','FT') and e['made'] is not None]
    pairs=pair(refs,[e['t'] for e in calls])
    assert len(pairs)==len(refs)==12
    links=rows('linked')
    source={r['t']:r for r in rows('linked',native)}
    lift=rows('proposals')
    rim=rows('rim')
    report=read(folder/'analysis.json')
    score=ev.legacy.check_releases(g,report)
    counts=Counter()
    for i,t in sorted(enumerate(refs),key=lambda q:q[1]):
        event=calls[pairs[i]]
        assert event['rim'] is not None
        live=[r for r in links if abs(r['t']-t)<=1]
        offsets=[dist(r['box'][:2],source[r['t']]['box'][:2])*4/3 for r in live if r['t'] in source]
        proposal=any(abs(p['t']-t)<=1.5 for p in lift)
        hoop=any(abs(p['t']-event['rim'])<=.8 for p in rim)
        ok=t not in score['unanswered_or_wrong']
        flags=dict(link=bool(live),overlap=bool(offsets),near=min(offsets,default=999)<=45,
                   lift=proposal,rim=hoop,both=proposal and hoop,correct=ok)
        counts.update(flags)
        print(g,t,' '.join(k for k in flags if flags[k]))
    assert counts['correct']==score['all']['x']
    print(g,folder.name,dict(counts))
    return counts

if __name__=='__main__':
    assert __debug__
    for mode in sys.argv[1:]:
        assert mode in ('2','paired','recover')
        total=Counter()
        for game in 'SQ':
            log=(P/f'fresh-r{game.lower()}-{mode}.log').read_text()
            assert 'Verified exports' in log
            folder=Path(log.splitlines()[0].split()[1])
            assert folder.parent==HOME
            total+=audit(game,folder)
        print(mode,dict(total))
