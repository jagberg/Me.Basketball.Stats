"""Cross-resolution agreement and changes at existing reviewed locations, scoring only."""
import sys
from pathlib import Path
from math import dist
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from outcomes import HOME,read,score_positions

def tracks(folder):
    assert folder.parent==HOME
    rows=read(folder/'proxy.linked.json')
    coordinates={r['t']:(4*x/3,4*(y-.1*h)/3) for r in rows for x,y,w,h in [r['box']]}
    assert len(rows)==len(coordinates)
    return rows,coordinates

for g,old,tag,day in [('S','ae7087c712','rs-repeat','08'),('Q','04978b33b8','rq-recover','22')]:
    directory=Path((P/f'fresh-{tag}.log').read_text().splitlines()[0].split()[1])
    _,base=tracks(HOME/f'run163-{g}')
    a,first=tracks(HOME/('research-20261219T015127Z-'+old))
    b,second=tracks(directory)
    both=base.keys()&first.keys()&second.keys()
    for name,group in [('saved',first),('trial',second)]:
        shared=base.keys()&group.keys()
        near={t for t in shared if dist(base[t],group[t])<=45}
        print(g,name,'close / far / native only / reduced only',len(near),len(shared-near),
              len(base.keys()-shared),len(group.keys()-shared),'three-way',len(near&both),len(both))
    marks=sum([read(P.parents[3]/'checks'/f'ruzzty-{key}.json')['2026-10-'+day]
           for key in ['positions','positions-validation','positions-extra','spaced']],[])
    assert len(set(t for t,_ in marks))==len(marks)==66
    before,after=[score_positions(marks,z)['cases'] for z in (a,b)]
    for r,s in sorted(zip(before,after,strict=True),key=lambda v:v[0]['t']):
        assert r['t']==s['t']
        if r['result']!=s['result'] or s['result']=='wrong':
            print(g,'%02d:%02d'%divmod(r['t'],60),r['result'],s['result'],round(s['error_px'],1) if s['error_px'] is not None else '')
