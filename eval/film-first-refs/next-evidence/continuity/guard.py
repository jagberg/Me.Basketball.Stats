"""Distinguish a competing catch from a separate, later ball control."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from consensus import choose

def guard(a,b):
    if not a or not b:return a or b
    if abs(a['frame']-b['frame'])>4 or len(a['body'].keys() & b['body'].keys())<2:return a
    return choose(a,b)

def convert(source):
    rows=json.loads(source.read_text())
    for r in rows:
        for k in list(r):
            if k in ('window','g','base','sparse') or k.endswith(('_combined','_replace','_fill')):continue
            r[k+'_guard']=guard(r['base'],r[k])
    (source.parent/('guard-'+source.name)).write_text(json.dumps(rows,separators=(',',':')))

if __name__=='__main__':
    a=dict(frame=100,body={'100':[1,1],'101':[2,2]})
    assert guard(a,dict(frame=105,body=a['body']))==a
    assert guard(a,dict(frame=101,body={'101':[80,80]}))==a
    assert guard(a,dict(frame=100,body={'100':[70,70],'101':[72,72]}))!=a
    for name in sys.argv[1:]:convert(P/name)
