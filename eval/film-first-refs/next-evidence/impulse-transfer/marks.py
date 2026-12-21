"""Comparison on marked, directly visible ball positions only."""
from pathlib import Path
import sys,json
from math import dist
from collections import Counter,defaultdict
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from measured import variants,a
from judge import sheets

def run(games,names):
    windows={(g,i):q for g,i,q,_ in a.inputs() if g in games}
    cases={}
    excluded=Counter()
    for group,file in sheets.items():
        for r in a.read(file)['windows']:
            g={'29Nov':'N','06Dec':'D'}[r['game']]
            if g not in games:continue
            key=min((k for k in windows if k[0]==g),key=lambda k:abs(windows[k]['window']['contact']-r['contact']))
            w=windows[key]['window']
            if abs(w['contact']-r['contact'])>1.5 or w['rim_x']!=r['rim']:
                excluded['outside_window']+=1
                continue
            for t,p,*_ in r['marks']:
                f=round(t*25)
                if p is None:excluded['no_ball']+=1;continue
                if not round(w['contact']*25)<=f<w['stop']:excluded['outside_frame']+=1;continue
                assert len(p)==2
                if (g,f) in cases:
                    assert cases[g,f][1]==p
                    excluded['duplicate']+=1
                cases[g,f]=(key,p)
    data={k:dict(variants(*k,windows[k],names)) for k,p in set((k,0)for k,_ in cases.values())}
    totals=defaultdict(Counter)
    for (g,f),(key,p) in cases.items():
        for name,path in data[key].items():
            verdict='missing'if f not in path else 'right'if dist(path[f],p)<=12 else 'wrong'
            totals[name][verdict]+=1
            for offset in [-8,8]:
                if f+offset in path and dist(path[f+offset],p)<=12:totals[name][offset]+=1
    print(games,len(cases),dict(excluded))
    for k,c in totals.items():print(k,*[c[t]for t in ['right','wrong','missing',-8,8]])
if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
