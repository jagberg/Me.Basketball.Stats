"""Pick the moments for a second look, by rule and without a sheet: ask.py READ.jsonl...
Every turnover and block, every W make, W threes and rebounds that were less than sure, W offensive rebounds and unnamed rebounds. Times only."""
import json,sys
from pathlib import Path
def shots(ev):
    """Version 3 also asks about every shot and free throw less than 0.8 sure, either team."""
    q=pick(ev)
    for e in sorted(ev,key=lambda e:e['t']):
        if e['type'] in('shot','ft') and e.get('sure',1)<.8 and all(abs(e['t']-t)>1.5 for t in q):q.append(e['t'])
    return sorted(q)
def close(ev):
    """Third look: every M miss from two, and each W trip to the line by its first throw."""
    ev=sorted(ev,key=lambda e:e['t']);trip=[]
    for e in ev:
        if e['type']=='ft' and e['team']=='W' and not(trip and e['t']-trip[-1][-1]['t']<45 and e['who']==trip[-1][-1]['who']):trip.append([e])
        elif e['type']=='ft' and e['team']=='W':trip[-1].append(e)
    return [e['t'] for e in ev if e['type']=='shot' and e['team']=='M' and not e['made'] and e.get('value')!=3],[t[0]['t'] for t in trip]
def pick(ev):
    q=[]
    for e in sorted(ev,key=lambda e:e['t']):
        k,t,s=e['type'],e['t'],e.get('sure',1)
        if k in('turnover','block') or (k=='shot' and e['team']=='W' and (e['made'] or (e.get('value')==3 and s<.85))) or (k=='rebound' and (e['team']=='W' and e['kind']=='off' or s<.8 or e.get('who') is None)):
            if not q or t-q[-1]>1.5:q.append(t)
    return q
if __name__=='__main__':
    ev=[json.loads(l) for f in sys.argv[1:] for l in Path(f).read_text().splitlines() if l.strip()]
    for name,q in(('frozen second look',pick(ev)),('version 3 second look',shots(ev)),('close shots',close(ev)[0]),('trips to the line',close(ev)[1])):print(name,len(q),':',', '.join(f'{t:.1f}' for t in q))
