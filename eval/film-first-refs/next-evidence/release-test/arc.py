"""A short rise and uninterrupted descent is inconsistent with settled control."""
from pathlib import Path
import sys,json,numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from continue_path import data,travel,a,mirror,direct,perturb,median
from measured import fill

def arc(p,b,horizon=18):
    if not p or sum(v[3]for v in p['body'].values())>2:return False
    t=p['frame']
    x,y,h,_=p['body'][t]
    pts=[(f-t,(u-x)/h,(v-y)/h)for f,(u,v)in sorted(b.items())if t<=f<=t+horizon]
    if len(pts)<.75*horizon or pts[0][0]>1 or pts[-1][0]<horizon-2:return False
    ts,xs,ys=np.array(pts).T
    if np.max(np.diff(ts))>3:return False
    z=np.stack((ts*ts,ts,np.ones_like(ts)),axis=1)
    coef=np.linalg.lstsq(z,ys,rcond=None)[0]
    if coef[0]<=0 or np.max(abs(z@coef-ys))>.05:return False
    apex=-coef[1]/(2*coef[0])
    if not 2<=apex<=horizon-4:return False
    j=int(np.argmin(abs(ts-apex)))
    return bool(ys[0]-ys[j]>=.10 and ys[-1]-ys[j]>=.35 and abs(xs[j])>=.25)

def run():
    rows=[]
    for g,i,q,r in data():
        p=r['prior']
        w=q['window']
        paths=dict(perturb(g,i,q))
        b=paths['real']
        paths.update(mirror=mirror(g,i),wide=direct(g,i,'wide',w['start'],w['stop']),deim=direct(g,i,'deim',w['start'],w['stop']))
        paths['fill']=fill(b,paths['mirror'])
        r['first']=None if travel(p,b)else p
        for k,path in paths.items():
            r[k]=None if arc(p,path)or travel(p,path)else p
            if k in ('mirror','wide','deim'):r[k+'_arc']=None if arc(p,path)else r['first']
        for h in [16,18,20]:
            r[str(h)]=None if arc(p,b,h)else r['first']
        r['backed']=None if arc(p,b) and any(arc(p,paths[k])for k in ('mirror','wide','deim'))else r['first']
        rows.append(r)
    (P/'arc.json').write_text(json.dumps(rows,separators=(',',':')))
if __name__=='__main__':
    test=dict(frame=0,body={0:[0,80,100,True]})
    assert arc(test,{t:(35,60+.5*(t-6)**2)for t in range(19)})
    assert not arc(test,{t:(35,60+3*t)for t in range(19)})
    assert not arc(test,{t:(35,60+.5*(t-6)**2)for t in range(9)})
    run()
