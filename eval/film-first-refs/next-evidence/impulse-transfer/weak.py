"""Withhold sparse body proposals without corroboration. No named events."""
from pathlib import Path
import json,sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from challenge import a,parse,focused,baseline
from retention import support
from stable import group

def run():
    rows=[]
    for (g,i,q,row),ref in zip(a.inputs(),a.read(P/'confirmed.json'),strict=True):
        assert row['window']==ref['window']
        p=row['prior']=parse(ref['live'])
        for n in (2,3,4):
            row[f'head{n}']=p if p and sum(v[3] for v in p['body'].values())>=n else None
        if p and not row['head3']:
            path=baseline(q)
            views=[a.observations(g,i,v,q['window']['start'])for fn in (a.views,focused)for v in fn(g,i)]
            votes=[support(s,p,path)for s in views]
        for n in (1,2):
            row[f'corroborated{n}']=row['head3'] or (p if p and sorted(votes)[-2]>=n else None)
        rows.append(row)
    for k in ('prior','head3','corroborated1','corroborated2'):
        print(k,len(group(rows,k)))
    (P/'weak.json').write_text(json.dumps(rows,separators=(',',':')))

if __name__=='__main__':run()
