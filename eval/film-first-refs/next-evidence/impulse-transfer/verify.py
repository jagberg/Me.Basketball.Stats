"""Check the saved research evidence without opening film or re-running models."""
from pathlib import Path
import sys,json,hashlib
from collections import Counter
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from stable import a,group
from judge import evaluate,sheets
from timing import read
from score_reach import cp

def check():
    rows=a.read(P/'repeat.json')
    assert rows==a.read(P/'confirmed.json') and len(rows)==227
    for r,target,saved in zip(rows,a.read(P/'stable.json'),a.read(P/'adaptive.json'),strict=True):
        assert r['window']==target['window']==saved['window']
        assert r['live']==target['small']==saved['8']
    assert [len(group(rows,k))for k in ('previous','live')]==[91,93]
    table=evaluate(rows,['previous','live'])
    known=[v for vs in table.values()for v in vs if v['known']]
    assert len(known)==len({(v['g'],v['contact'])for v in known})==39
    for k,scores in [('previous',[6,11,13]),('live',[7,13,14])]:
        assert [sum(q['scores'][k]=='match'for q in g)for g in table.values()]==scores
        print(k,Counter(r['scores'][k]for r in known),cp(sum(scores),39))
    assert all(v['scores']['live']=='match' for v in known if v['scores']['previous']=='match')
    assert all(v['scores']['live']=='match' for v in table['original'] if v['g']=='D')
    assert sum(v['scores']['live']=='unsupported'for vs in table.values()for v in vs)==8
    assert sum(v['scores']['live']=='unresolved_body'for v in known)==5
    for v in known:
        if v['scores']['previous']!=v['scores']['live']:
            p=next(r['live']for r in rows if r['g']==v['g']and r['window']['contact']==v['contact'])
            print(v['g'],v['contact'],p['frame']/25,v['scores']['previous'],p['observed'])
    reach=Counter()
    for item in read():
        z=item['proposal']
        p=[x for x in rows if x['g']==z['g']][z['i']]['live']
        if p and -3<=p['frame']-z['t']<=10:reach[item['s']]+=1
    assert reach==dict(H=14,L=4,U=2)
    print('loose alerts',cp(reach['L'],5))
    for k in ['confirmed','repeat']:
        times=a.read(P/(k+'-time.json'))
        assert sum(times[g]['views']+times[g]['focus'] for g in 'ND')==30691
        print(k,[round(times[g]['wall'],2)for g in 'ND'])
    for detector,modes,total in [('rfplus',dict(wide='NDSQ',tight='ND'),62435),('deim',dict(wide='NDWAQS'),83820)]:
        count=0
        for mode,games in modes.items():
            for g in games:
                for i in range(dict(N=118,D=109,W=173,A=289,S=217,Q=131)[g]):
                    obj=a.zipped(P/'measurements'/detector/mode/g/f'{i:03}.json.gz')
                    assert len(obj['rows'])==obj['meta']['end']-obj['meta']['start']
                    count+=len(obj['rows'])
        print(detector,count)
        assert count==total
    for g in 'WASQ':
        data=a.read(P/f'{g}-dual.json')
        assert len(data)==dict(S=217,Q=131,A=289,W=173)[g]
        assert [{k:r[k]for k in ('old','rf')}for r in data]==a.read(P/f'{g}-single.json')
        print(g,[[sum(r[k][j][0]==4 for r in data)for j in range(5)]for k in ('old','rf','deim','both')])
    for label,path in sheets.items():print(label,hashlib.sha256(path.read_bytes()).hexdigest())
    print('Verified frozen comparisons and measurement counts')
if __name__=='__main__':
    assert __debug__
    check()
