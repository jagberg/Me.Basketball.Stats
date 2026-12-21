"""Score only after the complete proposal passes."""
from pathlib import Path
from collections import Counter
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from net_pulse import make,HOME
from prior import earlier
def read(path):return json.loads(path.read_bytes())
for level in ('native','low'):
    totals=Counter()
    for game,day in [('S','08'),('Q','22')]:
        data={r['t']:r for r in read(P/f'net-{level}{game}.json')}
        refs=sum([read(P.parents[3]/'checks'/f'ruzzty-net{name}.json')['2026-10-'+day]
                  for name in ('','-validation','-challenge')],[])
        assert len(set(t for t,_ in refs))==len(refs)
        for t,y in refs:
            if y is None:continue
            totals['makes' if y else 'misses']+=1
            if t not in data:
                totals['no_proposal']+=1
                continue
            row=data[t]
            totals['unresolved' if row['base'] is None else 'correct' if y==row['base'] else 'wrong']+=1
            if row['support']:
                totals['support_correct' if y else 'support_wrong']+=1
                if row['base'] is None:totals['additional_correct' if y else 'additional_wrong']+=1
                if row['base'] is False:totals['conflicts']+=1
            if game=='S' and t==1260.4:print(level,'foreground challenge',row)
    print(level,dict(totals))
for log in P.glob('fresh-rq*.log'):
    if 'Verified exports' not in log.read_text():continue
    folder=Path(log.read_text().splitlines()[0].split()[1])
    assert folder.parent==HOME
    for row in earlier(folder,read(folder/'analysis.json')['events']):
        print(log.name,row['release'],row['reason'],make(row['net']['positions'],row['pulse'],row['mesh']))
