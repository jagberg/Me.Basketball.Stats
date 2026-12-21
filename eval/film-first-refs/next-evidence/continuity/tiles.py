"""Evaluate fewer Vision requests on the identical saved frames, with tile boundaries preserved."""
import sys,json
from pathlib import Path
from math import dist
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from schedule import test,r,schedule
from stress import rival

def selected(q,base,pad,reach):
    js=schedule(q,base,pad)
    w=q['window']
    left=w['rim_x']-200
    ball={j:pts[0][1]-left for j,pts in enumerate(q['query']['short'])if pts}
    out={}
    for j in js:
        x=ball[min(ball,key=lambda u:abs(u-j))]
        out[j]=[dx for dx in (0,160) if (dx==0 and x<=240+reach) or (dx==160 and x>=160-reach)]
        if base:out[j].extend([400,80])
    return out

def compare(q,base,raw,pad,reach,cut):
    jobs=selected(q,base,pad,reach)
    filtered=[[[]for _ in row] for row in raw]
    for j,req in jobs.items():
        if 400 in req:filtered[1][j]=raw[1][j]
        if 80 in req:filtered[2][j]=raw[2][j]
        if 0 in req:filtered[0][j].extend(raw[0][j][:cut[j]])
        if 160 in req:filtered[0][j].extend(raw[0][j][cut[j]:])
    p=test(q,filtered,base) if jobs else base
    hidden=False
    if p:
        fx=dict(p,body={int(k):x for k,x in p['body'].items()})
        hidden=rival(raw[0],q,fx) and not rival(filtered[0],q,fx)
    return p,sum(map(len,jobs.values())),hidden

def run(proc,path):
    from dense import cv2,detect,saved
    from collections import Counter
    counts=Counter()
    hidden=Counter()
    data=[]
    cap=None
    for (g,i,q,role,pts),rec in zip(r.stream(),json.loads((P/'schedule.json').read_text()),strict=True):
        if not i:
            if cap:cap.release()
            cap=cv2.VideoCapture(str(saved(g).with_name('film.mp4')),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
        assert rec['window']==q['window']
        w=q['window']
        base=rec['base']
        if base:base['body']={int(f):v for f,v in base['body'].items()}
        raw=[r.observations(mode,g,i,q)for mode in ('split','wide','center')]
        cached=P/'cuts'/f'{g}{i:03}.json'
        if not cached.exists():
            js=schedule(q,base,4)
            cut={}
            if js:
                assert cap.set(1,w['start']+min(js))
                for j in range(min(js),max(js)+1):
                    assert cap.grab()
                    if j not in js:continue
                    ok,img=cap.retrieve()
                    assert ok and cap.get(1)==w['start']+j+1
                    x=w['rim_x']-200
                    left=detect(proc,path,img[:340,x:x+240],x,0)
                    assert raw[0][j][:len(left)]==left
                    cut[j]=len(left)
            cached.write_text(json.dumps(cut))
        cut={int(f):n for f,n in json.loads(cached.read_text()).items()}
        row={k:rec[k]for k in ('g','window','base','sparse','pad4')}
        for pad,reach in ((4,0),(4,40),(4,80),(2,40),(0,40)):
            key=f'p{pad}r{reach}'
            result,n,veto=compare(q,base,raw,pad,reach,cut)
            row[key]=result
            counts[key]+=n
            hidden[key]+=int(veto)
        data.append(row)
        if len(data)%50==0:print(len(data),flush=True)
    cap.release()
    assert len(data)==227
    (P/'tiles.json').write_text(json.dumps(data,separators=(',',':')))
    print(dict(counts),dict(hidden))

if __name__=='__main__':
    import tempfile,subprocess
    (P/'cuts').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        exe=Path(work)/'joints'
        subprocess.run(['swiftc',P/'joints.swift','-o',exe],check=True)
        with subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
            try:run(proc,Path(work)/'crop.png')
            finally:proc.stdin.close()
            assert proc.wait()==0
