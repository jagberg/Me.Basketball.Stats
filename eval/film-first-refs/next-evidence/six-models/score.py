"""Score after inference. Comparisons are development-only."""
from pathlib import Path
import sys,json,math
from collections import Counter
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'release-test'))
from escape import data,baseline,direct,a
from blackout import test,fill
from judge import evaluate
from timing import read
def audit(keys):
    marks=a.read(P/'marks.json')
    jobs=a.read(P/'jobs.json')
    outputs={k:a.read(P/(k+'.json'))for k in keys}
    for k,rec in outputs.items():
        assert {key:list(map(int,row))for key,row in rec['rows'].items()}==jobs
        print(rec['stats'])
    rows=[];paths={}
    for g,i,q,r in data():
        k=g+str(i);w=q['window'];p=r['prior']
        b=baseline(q)
        opts=dict(selected=b,existing=direct(g,i,'wide',w['start'],w['stop']))
        for key,rec in outputs.items():
            cls='1'if key in ('damo','rtm')else '0'
            preds=rec['rows'].get(k,{})
            for threshold in (.3,.1):
                raw={int(f):tuple(v[cls][1:])for f,v in preds.items()if cls in v and v[cls][0]>=threshold}
                name=key+str(threshold)
                opts[name]=raw
                opts[name+'fill']=fill(b,raw)
        for key in list(opts):
            if key.endswith('fill')or key=='selected':r[key]=test(p,opts[key])
        paths[k]=opts
        rows.append(r)
    totals={}
    for key in next(iter(paths.values())):
        counts=Counter()
        for k,f,xy in marks:
            pt=paths[k][key].get(f)
            counts['missing'if pt is None else 'hit'if math.dist(pt,xy)<=12 else 'wrong']+=1
        totals[key]=dict(counts)
        print(key,*[counts[c]for c in ['hit','wrong','missing']])
    methods=[k for k in rows[0]if k.endswith('fill')or k=='selected']
    table=evaluate(rows,methods)
    marks=read()
    event={}
    for k in methods:
        match=Counter(x['scores'][k]for group in table.values()for x in group if x['known'])
        reach=Counter()
        for item in marks:
            z=item['proposal']
            p=[r for r in rows if r['g']==z['g']][z['i']][k]
            if p and -3<=p['frame']-z['t']<=10:reach[item['s']]+=1
        event[k]=dict(match=match,reach=reach,changed=sum(r[k]!=r['selected']for r in rows))
        print(k,match['match'],reach['H'],reach['L'],event[k]['changed'])
    (P/'scores.json').write_text(json.dumps(dict(ball=totals,events=event),indent=1))
if __name__=='__main__':audit(sys.argv[1:])
