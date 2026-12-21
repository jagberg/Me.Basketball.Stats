"""Replay the whole pose challenger against the unchanged original proposals."""
from pathlib import Path
import json,sys
from copy import deepcopy
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from track import r,process
from consensus import support
from pair import pair,guard
from carry import build,bodies,contacts,select

def test(q,views,base):
    pose=support(process(q,views[0]))
    candidate=guard(base,pose)
    if not base or candidate!=base:return candidate
    w=q['window']
    start=w['start']
    c=round(w['contact']*25)
    ball={start+j:h[0][1:] for j,h in enumerate(q['query']['short']) if h and start+j>=c}
    votes=[]
    for raw in views:
        seq=build([(start+j,bodies(obs))for j,obs in enumerate(raw) if start+j>=c-4])
        votes.append(select(seq,[contacts(tr,ball) for tr in seq],True))
    return guard(base,pair(votes))

def changed(raw,kind,onset):
    if kind=='original':return raw
    if kind.startswith('drop'):return [obs if j%5!=int(kind[-1]) else [] for j,obs in enumerate(raw)]
    if kind=='gap':return [obs if not onset<=j<onset+2 else [] for j,obs in enumerate(raw)]
    if kind.startswith('t'):
        delta=int(kind[1:])
        return [raw[j+delta] if 0<=j+delta<len(raw)else [] for j in range(len(raw))]
    if kind.startswith('x'):
        return [[[[x+int(kind[1:]),y,c]for x,y,c in p]for p in obs]for obs in raw]
    assert kind in ('swap','weaker')
    out=deepcopy(raw)
    for obs in out:
        for p in obs:
            if kind=='swap':p[5],p[6]=p[6],p[5]
            else:min(p[5:7],key=lambda pt:pt[2])[2]=0
    return out

def main():
    cases=['original','drop0','drop1','drop2','drop3','drop4','x-3','x3','x-60','x60','t-8','t8','swap','weaker','gap']
    out=[]
    for (g,i,q,role,points),prior in zip(r.stream(),json.loads((P/'pair.json').read_text()),strict=True):
        assert q['window']==prior['window'] and g==prior['g']
        rec={k:prior[k] for k in ('g','window','base','sparse')}
        views=[r.observations(mode,g,i,q)for mode in ('split','wide','center')]
        base=rec['base']
        if base:base['body']={int(k):v for k,v in base['body'].items()}
        onset=(base['frame'] if base else round(q['window']['contact']*25))-q['window']['start']
        for kind in cases:
            rec[kind]=test(q,[changed(raw,kind,onset)for raw in views],base)
        assert json.loads(json.dumps(rec['original']))==prior['short_carry_joint']
        out.append(rec)
        if len(out)%30==0:print(len(out),flush=True)
    assert len(out)==227
    (P/'perturb.json').write_text(json.dumps(out,separators=(',',':')))
if __name__=='__main__':main()
