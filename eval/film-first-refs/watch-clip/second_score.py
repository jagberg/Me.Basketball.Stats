"""Exp-258 scoring by plan-258.md. usage: second_score.py ANSWERS"""
import json,sys
from pathlib import Path
D=Path(sys.argv[1])
import native257 as n
K=json.loads(Path('out/second-key.json').read_text());A,B=({int(k):v for k,v in json.loads((D/f'{x}.json').read_text()).items()}for x in'AB')
add={g:[]for g in n.t.G};ok=0
for r in sorted(K,key=lambda r:(r['type'],-A[r['n']]['reb']-B[r['n']]['reb'])):
    a,b=A[r['n']],B[r['n']];m=(a['reb']+b['reb'])/2;real=r['type']=='control'or n.real(r['game'],r)
    print(r['type'],r['n'],r['game'],f"{int(r['t']//60)}:{r['t']%60:05.2f}",r['kind'],'REAL'if real else'-','old',round(r.get('old',0)),'new',a['reb'],b['reb'],a['side'],b['side'],'|',a['why'][:110],'|',b['why'][:110])
    if r['type']=='control':ok+=m>=80
    elif m>=80 and a['side']==b['side']and a['side']in('off','def'):add[r['game']].append(dict(t=r['t'],kind='oreb'if a['side']=='off'else'dreb'))
print('controls at 80:',ok,'of 8; added',add);n.t.score('app alone',lambda g:n.app[g]);n.t.score('with second look',lambda g:n.app[g]+add[g])
