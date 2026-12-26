"""Find places where a play-by-play does not hang together, without any score sheet: chain.py EVENTS.jsonl...
Every possession must end in a make, a defensive rebound, a turnover or free throws, and the next play must belong to the right team."""
import json,sys
from pathlib import Path
O={'W':'M','M':'W'};clock=lambda t:f'{int(t//60)}:{t%60:04.1f}'

def gaps(ev,half=()):
    ball=None;out=[];last=None;pending=None
    for e in sorted(ev,key=lambda e:e['t']):
        k,s,t=e['type'],e['team'],e['t']
        if k in('foul','sub','steal','block'):continue
        if last is not None and any(last<h<=t for h in half):ball=pending=None
        if k in('shot','ft','turnover'):
            if pending and k!='ft':out.append((pending,t,'no rebound after a miss'))
            if ball and s!=ball and k!='ft':out.append((last,t,f'{ball} had the ball, then {s} has a {k}'))
            pending=None;made=e.get('made')
            if k=='turnover' or (k=='shot' and made):ball=O[s]
            elif k=='ft':ball=O[s] if made else None;pending=None
            else:ball=None;pending=t
        elif k=='rebound':
            ball=s;pending=None
        last=t
    return out

def load(files):return [json.loads(l) for f in files for l in Path(f).read_text().splitlines() if l.strip()]
if __name__=='__main__':
    g=gaps(load(sys.argv[1:]),(1700,));print(len(g),'breaks');[print(f'{clock(a)} to {clock(b)}: {w}') for a,b,w in g]
