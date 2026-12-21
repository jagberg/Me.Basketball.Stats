"""Only a changed decision pays for full context. Shared by replay and video."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from economy import a,parse,solve,focused
from selective import preliminary,final

def evaluate(g,i,q,p,radius,extract):
    candidate=solve(g,i,q,p,radius,extract)
    if candidate==p:return p
    start=q['window']['start']
    def restore(focus):
        return [a.observations(g,i,v,start)for v in extract(set(range(91)),focus)]
    split=restore(False)
    trials=list(preliminary(split,q,p))
    return final(split,restore(True),trials,p,q['window']['stop'])

def run():
    counts={}
    rows=[]
    for (g,i,q,row),old in zip(a.inputs(),a.read(P/'stable.json'),strict=True):
        assert row['window']==old['window']
        raw=a.views(g,i)
        tight=focused(g,i)
        valid=set(map(int,a.zipped(P/'measurements/focus'/g/f'{i:03}.json.gz')['views']))
        row['target']=parse(old['small'])
        for r in (4,6,8):
            seen={True:set(),False:set()}
            def extract(frames,focus):
                keep=frames&valid if focus else frames
                counts[g,r]=counts.get((g,r),0)+len(keep-seen[focus])*(3 if focus else 4)
                seen[focus].update(keep)
                return [[pts if j in keep else []for j,pts in enumerate(v)]for v in (tight if focus else raw)]
            row[str(r)]=evaluate(g,i,q,parse(row['previous']),r,extract)
        rows.append(row)
    for r in ('4','6','8'):
        diff=[(q['g'],q['window']['contact'])for q in rows if q['target']!=q[r]]
        print(r,len(diff),diff[:6])
    print(counts)
    (P/'adaptive.json').write_text(json.dumps(rows,separators=(',',':')))

if __name__=='__main__':run()
