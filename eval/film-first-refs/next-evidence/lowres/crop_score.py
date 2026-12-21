"""Assess a downward crossing under two locked confidence requirements."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent
def route(rows,limit):
    points={f:(x,y) for f,dets in rows if dets for s,x,y,_,_ in dets[:1] if s>=limit}
    for f,(x,y) in points.items():
        if abs(x)>.42 or abs(y)>.31:continue
        pre=[k for k,(u,v) in points.items() if f-5<=k<f and abs(u)<.72 and v<min(-.30,y-.18)]
        post=[k for k,(u,v) in points.items() if f<k<=f+5 and abs(u)<.44 and max(.22,y+.15)<v<.9]
        late=[k for k,(u,v) in points.items() if f+3<=k<=f+12 and abs(u)<.80 and .75<v<1.8]
        if pre and post and late and min(post)<max(late):
            return [max(pre),f,min(post),max(late)]
    return None

if __name__=='__main__':
    sample=[[n,[[.7,0,y,.5,.5]]] for n,y in enumerate((-.6,-.3,0,.3,.6,.9))]
    assert route(sample,.3) and not route(sample[:-1],.3)
    for limit in (.3,.12):
        scores=[]
        for g,day in [('Q','22'),('S','08')]:
            data={}
            for line in (P/f'crop-{g}.jsonl').read_text().splitlines():
                r=json.loads(line)
                path=route(r['rows'],limit)
                if r['source']=='prior':
                    print('prior',limit,path)
                    continue
                assert r['t'] not in data
                data[r['t']]=r['rows']
            refs=sum([json.loads((P.parents[3]/'checks'/f'ruzzty-net{name}.json').read_text())['2026-10-'+day]
                  for name in ('','-validation','-challenge')],[])
            base={r['t']:r for r in json.loads((P/f'net-low{g}.json').read_text())}
            for t,y in refs:
                if y is not None:
                    rows=data[t]
                    scores.append((y,route(rows,limit),base[t]['support'],base[t]['base'],len(rows)))
        assert len(scores)==63
        for label in (True,False):
            group=[r for r in scores if r[0]==label]
            print(limit,label,len(group),'observed windows',sum(bool(r[4]) for r in group),'crossings',sum(bool(r[1]) for r in group),'both',sum(bool(r[1]) and r[2] for r in group),'crossing on unknown',sum(bool(r[1]) and r[3] is None for r in group))
