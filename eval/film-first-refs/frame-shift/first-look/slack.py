"""Replay the release proposal step from saved caches with one shared slack on every tolerance. s=0 must equal the app."""
import json,sys,importlib.util,re
from pathlib import Path
import numpy as np
APP=Path(__file__).resolve().parents[4];R=APP/'eval/film-first-refs'
sys.path.insert(0,str(APP))
import ruzzty_lift
sp=importlib.util.spec_from_file_location('fshift',R/'frame-shift/score.py');S=importlib.util.module_from_spec(sp);sp.loader.exec_module(S);ev=S.ev
H=Path.home()/'Movies/GloryLeague/Development/ruzzty'
def out(k,g,label):
    t=(R/f'frame-shift/logs/{label}-k{k}-{g}.log').read_text();return Path(re.search(r'New output (/Users.*)',t)[1])
RUNS={('Q',0):H/'run163-Q',('S',0):H/'run163-S',('Q',2):out(2,'Q','base'),('S',2):out(2,'S','base'),('Q',5):out(5,'Q','control'),('Q',25):out(25,'Q','control')}
src=(APP/'ruzzty_lift.py').read_text();src=src[src.index('def propose('):src.index('def generate(')]
def variant(s):
    """Upper limits grow by (1+s), lower limits shrink by (1-s)."""
    u=lambda v:f'({v}*{1+s})';l=lambda v:f'({v}*{1-s})'
    subs=[('min(error)>.4',f'min(error)>{u(.4)}'),('min(error)+.12',f'min(error)+{u(.12)}'),
          ('player[-1]<.32 or player[6]<.32',f'player[-1]<{l(.32)} or player[6]<{l(.32)}'),('abs(px-x)>.40*h',f'abs(px-x)>{u(.40)}*h'),
          ('not .19*h<py-y<.84*h',f'not {l(.19)}*h<py-y<{u(.84)}*h'),('v>.43 for v in support',f'v>{l(.43)} for v in support'),
          ('max(support)<.62',f'max(support)<{l(.62)}'),('.15*h<dy<1.25*h and abs(dx)<h',f'{l(.15)}*h<dy<{u(1.25)}*h and abs(dx)<{u(1)}*h'),
          ('u[2]>.33',f'u[2]>{l(.33)}'),('u[4]<py-.53*h',f'u[4]<py-{l(.53)}*h'),('v[4]>y-.20*h',f'v[4]>y-{l(.20)}*h'),
          ('>.46*h*(k-1)',f'>{u(.46)}*h*(k-1)'),('>.50*h*(k-1)',f'>{u(.50)}*h*(k-1)'),('objects[:,2]>.19',f'objects[:,2]>{l(.19)}'),('max(r[2],u[2],v[2])<.25',f'max(r[2],u[2],v[2])<{l(.25)}')]
    c=src
    for a,b in subs:
        assert c.count(a)==1,(c.count(a),a);c=c.replace(a,b)
    ns=dict(np=np,index=ruzzty_lift.index);exec(c,ns);return ns['propose']
if __name__=='__main__':
    truth={g:[e['t'] for e in ev.rows(g)[0]['events'] if e['kind']in('fga','ft')] for g in 'QS'}
    data={}
    for key,p in RUNS.items():
        d=np.load(p/'proxy.lift.npz');data[key]=(d['people'],d['objects'],float(d['line']),np.load(p/'proxy.arc.npy'),json.loads((p/'proxy.rim.json').read_text()))
    for s in(0,.1,.2,.3,.4,.5):
        f=variant(s);row=[]
        for (g,k),a in data.items():
            pr=f(*a);t=[q['t']-k/25 for q in pr]
            if s==0:assert pr==json.loads((RUNS[g,k]/'proxy.proposals.json').read_text()),(g,k)
            hit=sum(any(abs(u-v)<=1.0 for u in t)for v in truth[g]);row.append(f'{g}{k}: {hit}/{len(truth[g])} of {len(t)}')
        print('slack',s,' | '.join(row),flush=True)
