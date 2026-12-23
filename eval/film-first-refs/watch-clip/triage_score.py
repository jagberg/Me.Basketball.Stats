"""Exp-265 first pass: what is flagged. usage: triage_score.py K ANSWERS_DIR [FLAG]  writes out/triage-K-flags.json"""
import json,sys
from pathlib import Path
K=sys.argv[1];D=Path(sys.argv[2]);F=int((sys.argv+['20'])[3]if len(sys.argv)>3 else 20)
key=json.loads(Path(f'out/triage-{K}-key.json').read_text());A={}
for f in sorted(D.glob('*.json')):A.update(json.loads(f.read_text()))
sys.argv=['x','0'];import ten as t
miss=[f"{r['sheet']}{r['row']}"for r in key if f"{r['sheet']}{r['row']}"not in A];print('moments',len(key),'without answer',len(miss),miss[:5])
key=[dict(r,**A[f"{r['sheet']}{r['row']}"])for r in key if f"{r['sheet']}{r['row']}"in A];TK=('tov','stl','blk');m=lambda x:f"{int(x//60)}:{x%60:05.2f}"
fl=[r for r in key if max(r[k]for k in TK)>=F];print('flagged for turnover, steal or block',len(fl),{g:sum(r['game']==g for r in fl)for g in t.G})
hit=n=0
for g in t.G:
    for e in t.truth(g,TK):
        near=[r for r in key if r['game']==g and abs(r['t']-e['t'])<=2];b=max(near,key=lambda r:max(r[k]for k in TK),default=None);n+=1;ok=bool(b)and max(b[k]for k in TK)>=F;hit+=ok;print('  ',g,e['kind'],m(e['t']),'FLAGGED'if ok else'no',{k:b[k]for k in TK}if b else None)
print('reviewed plays flagged',hit,'of',n)
for kind,kinds,f in(('shot',t.SHOT,50),('reb',t.REB,50)):
    T=[(g,e)for g in t.G for e in t.truth(g,kinds)];ok=[any(r['game']==g and abs(r['t']-e['t'])<=2 and r[kind]>=f for r in key)for g,e in T];print(kind,'flag',f,sum(r[kind]>=f for r in key),'moments; real ones reached',sum(ok),'of',len(T),'| the missed ones:',[(g,m(e['t']))for(g,e),o in zip(T,ok)if o and(g,m(e['t']))in{('N','4:18.56'),('Q','11:56.28'),('Q','41:36.24'),('Q','24:07.04'),('Q','41:29.20'),('N','31:02.80')}])
Path(f'out/triage-{K}-flags.json').write_text(json.dumps(fl))
