"""Decide by time and body agreement, without named identity or reference events."""
from pathlib import Path
import sys,json
from math import dist
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from track import agree

def support(t):
    a=t['full']
    if not a or a['near']<2 or a['rivals']:return None
    if all(agree(a,t[k])for k in ('even','odd','direct')):return t['direct']
    return None

def choose(a,b):
    if not a:return b
    if not b or agree(a,b):return a
    return b

def assess(sources):
    batches=[json.loads((P/('track-'+src+'.json')).read_bytes()) for src in sources]
    rows=[]
    for batch in zip(*batches,strict=True):
        first=batch[0]
        assert all(t['window']==first['window'] and t['g']==first['g'] and t['base']==first['base']for t in batch)
        row={k:first[k]for k in ('g','window','base','sparse')}
        base=first['base']
        votes=[support(x) for x in batch]
        for name,p in zip(sources,votes):
            row[name]=p
            row[name+'_replace']=choose(base,p)
            row[name+'_fill']=base or p
        if len(votes)>1:
            consensus=next((a for i,a in enumerate(votes)if any(agree(a,b)for b in votes[i+1:])),None)
            row['consensus']=consensus
            row['replace']=choose(base,consensus)
            row['fill']=base or consensus
        rows.append(row)
    return rows

if __name__=='__main__':
    assert agree(None,None) is False
    inputs=sys.argv[1:]
    out=assess(inputs)
    assert len(out)==227
    (P/('consensus-'+'-'.join(inputs)+'.json')).write_text(json.dumps(out))
