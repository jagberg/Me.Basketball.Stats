"""Anonymous ball candidates in 1080p film coordinates and 720p equivalent paths."""
from pathlib import Path
import sys,json,gzip,runpy
from math import hypot,dist
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from transfer import INPUT,MOVING
from ordered import decide
from broken_bounce import deflected
from events.crop_tracks import ball_path
rules=runpy.run_path(str(MOVING/'carom-transfer.py'))

def rows(g,o):
    schedule=json.loads(INPUT[g][1].read_text())
    for i,cue in enumerate(schedule):
        path=P/'observations'/('native'+str(o))/g/f'{i:03}.json.gz'
        with gzip.open(path) as fp:d=json.load(fp)
        meta=d['meta']
        assert meta['index']==i and meta['offset']==o and meta['start']==round(cue['time']*25)-22
        assert len(d['rows'])==91
        yield d

def near(meta,frame,boxes):
    dx=meta['x']-meta['left']
    dy=meta['y']-meta['top']
    hoops=[q for q in boxes if q[0]==10 and q[1]>=.3]
    if not hoops:return []
    _,_,x,y,w,h=min(hoops,key=lambda q:hypot(q[2]-dx,q[3]-dy))
    if hypot(x-dx,y-dy)>92 or not .035*520<w<.27*520:return []
    return [[frame,round((u-x)/w,4),round((v-y)/w,4)] for k,s,u,v,*_ in boxes
            if k==1 and s>=.3 and abs((u-x)/w)<1.6 and -2.5<(v-y)/w<1.7]

def cue(hits):
    pairs=sorted({(a,b)for a,x,y in hits for b,u,v in hits if 2<=b-a<=10 and
                  abs(x)<.50 and abs(u)<.50 and -.95<y<-.13 and .23<v<1.10})
    row=dict(hits=hits,crossing_pairs=pairs)
    label=decide([row],rules['cue'],rules['carom'])
    if label=='unknown' and deflected(row):return 'carom_hint'
    return label

def combine(votes):
    valid=set(votes)-{'unknown'}
    return next(iter(valid)) if len(valid)==1 else 'conflict' if valid else 'unknown'

def path(d):
    m=d['meta']
    start=m['start']
    hits=[];frames=[]
    for j,boxes in enumerate(d['rows']):
        f=start+j
        if j<45:hits.extend(near(m,f,boxes))
        pts=[(s,(x+m['left'])/1.5,(y+m['top'])/1.5) for k,s,x,y,*_ in boxes if k==1 and s>=.3]
        frames.append((f,pts,[]))
    phases=[cue([v for v in hits if (v[0]-start)%2==ph]) for ph in (0,1)]
    # A separate path must begin at a measured approach, not a late reappearance.
    anchored=[]
    for f,x,y in hits:
        if hypot(x,y)>1:continue
        for _,bx,by in frames[f-start][1]:
            if hypot(bx*1.5-m['x'],by*1.5-m['y'])>125:continue
            if len(frames[f-start][1])!=1:continue
            anchored.append((hypot(x,y),f,bx,by))
    chain=[]
    if anchored:
        _,f,x,y=min(anchored)
        source=frames[f-start:]
        chain=ball_path([(f,[(100.,x,y)],[])]+source[1:])
        assert chain[0]==(f,x,y)
    return dict(index=m['index'],t=(start+22)/25,even=phases[0],odd=phases[1],combined=combine(phases),
                ball_frames=sum(bool(v[1]) for v in frames),approaches=len(anchored),path=chain,
                hit_frames=len(set(z[0] for z in hits)),seconds=d['seconds'])

if __name__=='__main__':
    assert combine(['unknown','carom_hint'])=='carom_hint'
    assert combine(['carom_hint','passage_hint'])=='conflict'
    for arg in sys.argv[1:]:
        g,o=arg[0],int(arg[1:])
        records=[path(d) for d in rows(g,o)]
        assert len(records)==INPUT[g][2]
        (P/(arg+'-paths.json')).write_text(json.dumps(records))
        print(arg,len(records),sum(len(r['path'])>=6 for r in records),round(sum(r['seconds']for r in records),1))
