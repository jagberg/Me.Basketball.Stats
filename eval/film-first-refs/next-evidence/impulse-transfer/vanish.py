"""Can a short two-wrist catch before ball loss recover missing proposals?"""
from pathlib import Path
import json,sys
from math import dist
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from challenge import a,perturb,parse,focused

def candidates(seq,path):
    for f,pt in path.items():
        if any(t in path for t in range(f+1,f+5)):continue
        prior=[path[t]for t in range(f-5,f)if t in path]
        if len(prior)<3:continue
        for tr in seq:
            if f not in tr:continue
            h=tr[f][3]
            if dist(prior[0],pt)<.15*h:continue
            if any(p[2]<.3 or dist(p[:2],pt)>.15*h for p in tr[f][4][5:7]):continue
            near=[t for t in range(f-2,f)if t in path and t in tr and any(p[2]>=.3 and dist(p[:2],path[t])<=.15*h for p in tr[t][4][5:7])]
            if not near:continue
            body={u:[*r[0],r[3],True] for u,r in tr.items() if near[0]<=u<=f+7}
            if max(body)<f+4:continue
            yield dict(frame=near[0],last=max(body),body=body,observed=len(near)+1,exit=f)

def propose(families,path):
    pairs=[[p for seq in family for p in candidates(seq,path)] for family in families]
    for p in sorted(pairs[0],key=lambda p:p['frame']):
        if not any(a.agree(p,q)for q in pairs[1]):continue
        f=p['exit']
        for family in families:
            for seq in family:
                for tr in seq:
                    if f not in tr or dist(tr[f][0],p['body'][f][:2])<=12:continue
                    if any(w[2]>=.3 and dist(w[:2],path[f])<=.15*tr[f][3]for w in tr[f][4][5:7]):return None
        return p

def run():
    rows=[]
    for (g,i,q,row),ref in zip(a.inputs(),a.read(P/'rescue.json'),strict=True):
        assert row['window']==ref['window']
        seq=[[a.observations(g,i,v,q['window']['start'])for v in views(g,i)]for views in (a.views,focused)]
        row['prior']=ref['real']
        for key,path in perturb(g,i,q):
            path={f:p for f,p in path.items()if f<q['window']['stop']}
            p=propose(seq,path)
            if p and p['exit']>=q['window']['stop']-4:p=None
            row[key]=p
            if key=='real':row['combined']=row['prior'] or p
        rows.append(row)
    (P/'vanish.json').write_text(json.dumps(rows,separators=(',',':')))

if __name__=='__main__':
    assert not propose([[],[]],{})
    run()
