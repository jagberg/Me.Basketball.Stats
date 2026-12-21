"""Require existing net evidence before treating a crossing as passage."""
from pathlib import Path
from collections import Counter
from time import monotonic
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from paths import rows,near,cue,combine
from deflection import resolve
from transfer import HOME,INPUT,cv2,np
from supported import refine
from scan import INPUT as WHATEVER
from contextlib import chdir
from transfer import MOVING
with chdir(MOVING):
    from pulse import measure

def evidence(hits,t):
    pairs=sorted({(a,b)for a,x,y in hits for b,u,v in hits if 2<=b-a<=10 and
                  abs(x)<.50 and abs(u)<.50 and -.95<y<-.13 and .23<v<1.10})
    return dict(t=t,hits=hits,crossing_pairs=pairs)

def decide(row,pulse):
    hits=row['hits']
    old=refine(cue(hits),[row],{row['t']:pulse})
    new=resolve(hits,old) if not row['crossing_pairs'] else old
    return old,new

def historical():
    stored=json.loads((HOME/'pulse.json').read_text())
    for g,file,name in [('S','spars-probe','Spars'),('Q','carom-transfer','Dolphins')]:
        data=json.loads((HOME/(file+'.json')).read_text())
        out=[]
        for row in data['raw']:
            pulse=next((a for a in stored if a['game']==name and a['t']==row['t']),None)
            if row['crossing_pairs']:assert pulse is not None
            out.append(decide(row,pulse))
        if g=='S':
            src=json.loads((HOME.parents[1]/'run163-S/analysis.json').read_text())
            shots=[e for e in src['events'] if e['type'] in ('FG','FT') and e['status'] in ('Confirmed','Probable')]
            assert all(e['rim']==r['t']for e,r in zip(shots,data['raw'],strict=True))
            ys=[e['made']for e in shots]
        else:
            ys=[e['film_expected']=='make'for e in data['comparison_rows']]
        assert len(out)==len(ys)==12
        for j in (0,1):
            print(g,j,Counter('unknown' if v[j]=='unknown' else 'agree' if (v[j]=='passage_hint')==y else 'conflict' for v,y in zip(out,ys)))

def live(g,offset):
    t0=monotonic()
    src,schedule,n=INPUT[g]
    cap=cv2.VideoCapture(str(src),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
    objects=np.load((WHATEVER if g=='W' else HOME/'aces05')/'proxy.npz')['objects']
    out=[]
    for case,d in zip(json.loads(schedule.read_text()),rows(g,offset),strict=True):
        m=d['meta']
        start=m['start']
        hits=[p for j,boxes in enumerate(d['rows'][:45])for p in near(m,start+j,boxes)]
        phases=[]
        for ph in (0,1):
            row=evidence([p for p in hits if (p[0]-start)%2==ph],case['time'])
            pulse=measure(cap,objects,row,case['hoop']) if row['crossing_pairs'] else None
            old,new=decide(row,pulse)
            phases.append(dict(old=old,new=new,pulse=pulse))
        out.append(dict(t=case['time'],phases=phases,**{k:combine([p[k]for p in phases])for k in ('old','new')}))
    cap.release()
    assert len(out)==n
    (P/f'{g}{offset}-net.json').write_text(json.dumps(out))
    print(g,offset,round(monotonic()-t0,2),*[Counter(r[k] for r in out) for k in ('old','new')])
    if g=='W':
        from assess_paths import reviews
        for t,expected in reviews():
            r=min(out,key=lambda v:abs(v['t']-t))
            print(t,expected,*([r['old'],r['new']] if abs(r['t']-t)<=2 else ['unreached']))

if __name__=='__main__':
    historical()
    for arg in sys.argv[1:]:live(arg[0],int(arg[1:]))
