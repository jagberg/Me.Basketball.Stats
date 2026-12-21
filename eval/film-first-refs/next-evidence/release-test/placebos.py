"""Run frozen post-contact check under known displacements."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from continue_path import travel,shifted,data,baseline
rows=[]
for g,i,q,r in data():
    b=baseline(q)
    for n in range(-24,25,2):
        r[str(n)]=None if travel(r['prior'],shifted(b,n))else r['prior']
    rows.append(r)
assert len(rows)==227
(P/'placebos.json').write_text(json.dumps(rows,separators=(',',':')))
