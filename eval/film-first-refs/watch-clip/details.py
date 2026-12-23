"""Exp-254 scoring. usage: details.py K [ANSWERS]   joins judge details to the joined shots and runs the unchanged ten-stat scorer"""
import json,sys
from pathlib import Path
K=sys.argv[1];D=sys.argv[2]if len(sys.argv)>2 else f'out/detail{K}-answers';sys.argv=['x',K]
import ten as t
key=json.loads(Path(f'out/detail-{K}-key.json').read_text());A={}
for f in Path(D).glob('*.json'):A.update({int(a):b for a,b in json.loads(f.read_text()).items()})
missing=[r['n']for r in key if r['n']not in A];print('sheets without answers',missing)
J={(r['game'],round(r['t'],2)):A.get(r['n'])for r in key}
def look(first):
    def f(g,d,src):
        a=J.get((g,round(d['t'],2)))
        if not a:return d
        k=str(a['kind']);j=dict(made=a['made']>=50,value=None if k=='ft'else int(k))
        if first=='judge':return dict(d,kind='ft'if k=='ft'else'fga',**j)
        return dict(d,made=d['made']if d['made']is not None else j['made'],value=d['value']if d['value']is not None else j['value'])
    return f
if __name__=='__main__':
    app={g:t.app(g)for g in t.G};rest=lambda g,*k:[p for p in app[g]if p['kind']not in k]
    for name in('app','judge'):
        ok=[0,0,0,0];bad=[]
        for g in t.G:
            T=[dict(e,t=t.when(g,e))for e in t.ev.rows(g)[0]['events']]
            for p in t.shots(g,app[g],look(name)):
                e=t.near(p['t'],T,t.SHOT)
                if not e:continue
                m=p['made']==e['made'];v=(p['kind'],p['value']if p['kind']=='fga'else None)==(e['kind'],e.get('value')if e['kind']=='fga'else None);ok[0]+=1;ok[1]+=m;ok[2]+=v
                if not(m and v):n=next(r for r in key if r['game']==g and round(r['t'],2)==round(p['t'],2));bad.append((n['n'],g,round(p['t'],1),'basket'if n['exact']else'NO BASKET',(p['kind'],p['value'],p['made']),'true',(e['kind'],e.get('value'),e['made']),(J[g,round(p['t'],2)]or{}).get('made')))
        print(name,'first: matched',ok[0],'make right',ok[1],'kind right',ok[2]);[print('  ',b)for b in bad]
    t.score('judge shots, details unknown',lambda g:rest(g,*t.SHOT)+t.shots(g,app[g]))
    for name in('app','judge'):
        t.score(f'judge shots, {name} detail first',lambda g:rest(g,*t.SHOT)+t.shots(g,app[g],look(name)))
        t.score(f'  + judge rebounds',lambda g:rest(g,*t.SHOT,*t.REB)+t.shots(g,app[g],look(name))+t.boards(g,app[g]))
