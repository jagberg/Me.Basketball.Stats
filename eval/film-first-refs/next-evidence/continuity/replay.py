"""Anonymous recovery proposals. Stores only estimated poses and times for a separate judge."""
from pathlib import Path
import sys,json,gzip
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'anchor-test'))
from score_heads import e,merge
from heads import P as previous

def export(out):
    res,tr,view=out
    if not res:return None
    k=res['track']
    return dict(frame=res['frame'],last=res['last'],samples=res['samples'],observed=res['observed'],
                body={f:[*p,bool(view[f][k][3])] for f,p in tr[k].items() if res['frame']<=f<=res['last']})

def observations(mode,g,i,q):
    path=P/'observations'/mode/g/f'{i:03}.json.gz'
    with gzip.open(path)as fp:x=json.load(fp)
    assert x['meta']['window']==q['window'] and len(x['rows'])==91
    return x['rows']

def noses(raw,q,step=1,phase=0,shift=0):
    w=q['window']
    c=round(25*w['contact'])-w['start']
    return {str(j):[(x+shift,y,s) for (x,y,s),*_ in raw[j] if s>=.3]
            for j,pts in enumerate(q['query']['short']) if pts and 0<=j-c<=48 and (j-c)%step==phase}

def stream():
    for g in 'ND':
        old=e.read(previous/(g+'-heads.json'))
        src=e.BS/'joint'/(g+'.json')
        assert e.c.sha(src)==old['input']
        assert e.c.sha(e.P/(g+'.json'))==e.read(e.P/'run.json')[g]['output_sha']
        for i,(q,role,points) in enumerate(zip(e.read(src),e.read(e.P/(g+'.json')),old['rows'],strict=True)):
            assert role['window']==q['window']
            yield g,i,q,role,points

def solve(q,role,points,linear=True):
    return export(e.old.solve(merge(q,role,points,12),'joint',linear))

def run(modes):
    rows=[]
    for g,i,q,role,points in stream():
        b=solve(q,role,{})
        row=dict(g=g,window=q['window'],base=b,sparse=b or solve(q,role,points))
        for mode in modes:
            raw=observations(mode,g,i,q)
            for name,args in [('dense',()),('even',(2,0)),('odd',(2,1)),('right',(1,0,60)),('left',(1,0,-60))]:
                pts=noses(raw,q,*args)
                fused=solve(q,role,pts)
                row[mode+'_'+name]=fused
                row[mode+'_'+name+'_fallback']=b or fused
                if name=='dense':row[mode+'_direct']=solve(q,role,pts,False)
        rows.append(row)
    assert len(rows)==227
    out=P/('replay'+'-'.join(modes)+'.json')
    out.write_text(json.dumps(rows,separators=(',',':')))
    print('exported',len(rows),out.name)

if __name__=='__main__':run(sys.argv[1:])
