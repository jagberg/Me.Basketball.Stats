"""Research diagnostic for a field-goal fallback during a pan."""
import sys,json
from pathlib import Path
import numpy as np
import cv2 as cv
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from formation import analyze

def flight(q,hoop):
    v=np.subtract(q['end'],q['ball'])
    h=q['stance'][3]
    dx=hoop[0]-q['ball'][0]
    return bool(q['present']>=7 and len(q['flight'])>=3 and 1.<abs(dx)/h<2.5
                and v[1]<-.4*h and v[0]*np.sign(dx)>.25*h)

def pair(earlier,later,hoop,objects):
    if not 3<later['t']-earlier['t']<25:return False
    if not all(flight(q,hoop) for q in (earlier,later)):return False
    a,b=earlier['stance'],later['stance']
    if not .8<a[3]/b[3]<1.25:return False
    if np.linalg.norm(np.subtract(a[:2],b[:2]))>=.42*min(a[3],b[3]):return False
    if np.linalg.norm(np.subtract(earlier['ball'],later['ball']))>.4*min(a[3],b[3]):return False
    # Similar camera view around both flights, plus a basket observed more than once.
    for q in (earlier,later):
        rim=objects[(objects[:,1]==10)&(objects[:,2]>.15)&(abs(objects[:,0]-5*q['t'])<=7)]
        ok=(np.linalg.norm(rim[:,3:5]-hoop,axis=1)<rim[:,5])&(rim[:,5]>14)&(rim[:,5]<42)
        if len(np.unique(rim[ok,0]))<2:return False
    return True

def evidence(folder,events):
    rows=json.loads((folder/'proxy.proposals.json').read_text())
    with np.load(folder/'proxy.lift.npz') as z: people,objects=z['people'],z['objects']
    out=[]
    cap=cv.VideoCapture(str(folder/'proxy.mp4'))
    try:
        for index,e in enumerate(events):
            if e.get('made') is None or not e.get('hoop') or e.get('type') not in ('FG','FT'):continue
            later=[q for q in rows if abs(q['t']-e['t'])<=.4]
            if len(later)!=1:continue
            possible=[r for r in rows if pair(r,later[0],e['hoop'],objects)]
            if len(possible)!=1:continue
            views=[analyze(cap,people,dict(q,hoop=e['hoop'])) for q in (possible[0],later[0])]
            if not any(d and d['formation'] for d in views):continue
            out.append(dict(index=index,first=possible[0]['t'],second=e['t'],views=views,
                            proposed='FT' if str(e.get('source','')).startswith('lift_') else None))
    finally:cap.release()
    return out

if __name__=='__main__':
    for key in sys.argv[1:]:
        assert key in ('run163-S','run163-Q') or key.startswith('research-20261221T')
        assert Path(key).name==key
        folder=Path.home()/'Movies/GloryLeague/Development/ruzzty'/key
        events=json.loads((folder/'analysis.json').read_text())['events']
        result=evidence(folder,events)
        print(key,result)
        (P/f'pairs-{key}.json').write_text(json.dumps(result))

def revise(folder,events):
    audit=evidence(folder,events)
    changes=[]
    for row in audit:
        e=events[row['index']]
        if row['proposed']=='FT' and e['type']=='FG' and e.get('made') is not None:
            e['type']='FT'
            e['source']='paired_release_'+e['source']
            changes.append(row)
    return changes

def install(fusion):
    previous=fusion.process
    def process(base):
        calls,trace=previous(base)
        changes=revise(base.parent,calls)
        (base.parent/'pair-evidence.json').write_text(json.dumps(changes))
        if changes:
            data=json.loads(base.with_suffix('.analysis.json').read_text())
            linked=json.loads(base.with_suffix('.linked.json').read_text())
            fusion.render(base.parent,Path(data['video']),calls,linked,stem='fusion')
        print('Paired shot class revisions',len(changes),flush=True)
        return calls,trace
    fusion.process=process
