"""Challenge the split decision with missing wrists, rival detections and displaced skeletons."""
from pathlib import Path
from math import dist
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from consensus import support,choose
from track import process,r

def rival(raw,q,p):
    if not p:return False
    start=q['window']['start']
    for f,body in p['body'].items():
        j=int(f)-start
        hits=q['query']['short'][j]
        if not hits:continue
        for sk in raw[j]:
            if sk[0][2]>=.3 and dist(sk[0][:2],body[:2])<=12:continue
            if any(u[2]>=.3 and dist(u[:2],hits[0][1:])<=.18*body[2] for u in sk[5:7]):
                return True
    return False

def challenge(raw,q):
    orig=support(process(q,raw))
    yield 'unmodified',orig
    yield 'rival',None if rival(raw,q,orig) else orig
    for delta in [-60,60,-3,3]:
        poses=[[[[x+delta,y,c] for x,y,c in sk]for sk in row]for row in raw]
        yield 'x'+str(delta),support(process(q,poses))
    for delta in [-8,8]:
        poses=[raw[j+delta] if 0<=j+delta<len(raw) else [] for j in range(len(raw))]
        yield 't'+str(delta),support(process(q,poses))
    for phase in range(5):
        poses=[row if j%5!=phase else [] for j,row in enumerate(raw)]
        yield 'drop'+str(phase),support(process(q,poses))

def run(mode):
    before=json.loads((P/('consensus-'+mode+'.json')).read_text())
    rows=[]
    for (g,i,q,role,points),prev in zip(r.stream(),before,strict=True):
        assert prev['g']==g and prev['window']==q['window']
        row={k:prev[k]for k in ('g','window','base','sparse')}
        for key,proposal in challenge(r.observations(mode,g,i,q),q):
            row[key]=proposal
            row[key+'_combined']=choose(row['base'],proposal)
        assert json.loads(json.dumps(row['unmodified']))==prev[mode]
        rows.append(row)
    (P/('stress-'+mode+'.json')).write_text(json.dumps(rows))

if __name__=='__main__':run(sys.argv[1])
