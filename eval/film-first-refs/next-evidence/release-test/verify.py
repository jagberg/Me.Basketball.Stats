"""Recheck the six numeric schedules and the full saved development comparisons."""
from pathlib import Path
import sys,json
from collections import Counter
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from escape import a,I,data,baseline,direct
from blackout import test,fill
from judge import evaluate
from timing import read
from score_reach import cp
from stable import group

def result(rows,items,name):
    cases=[v for cases in items.values() for v in cases]
    known=[x for x in cases if x['known']]
    assert len(known)==39
    assert all(x['scores'][name]=='match' for x in known if x['scores']['prior']=='match')
    score=Counter(x['scores'][name]for x in known)
    score['unknown_proposals']=sum(x['scores'][name]=='unsupported'for x in cases)
    by_game={g:[r for r in rows if r['g']==g]for g in 'ND'}
    overlap=Counter()
    for v in reach:
        z=v['proposal']
        p=by_game[z['g']][z['i']][name]
        if p and -3<=p['frame']-z['t']<=10:overlap[v['s']]+=1
    return score,overlap

if __name__=='__main__':
    assert __debug__
    reach=read()
    assert Counter(v['s']for v in reach)==dict(H=78,L=5,U=8,X=5)
    rows=a.read(P/'stress-live.json')
    small=a.read(P/'live.json')
    cached=a.read(P/'blackout.json')
    arc=a.read(P/'arc.json')
    for r,s,c,v,(g,i,q,row) in zip(rows,small,cached,arc,data(),strict=True):
        assert r['g']==g and r['window']==q['window']==s['window']==c['window']==v['window']
        assert all(r[k]==s[k] for k in s)
        assert all(r[f'fill{j}']==c[f'fill{j}']for j in range(20))
        assert r['prior']==c['prior']==v['prior']
        r['arc']=v['real']
        r['bridge']=c['raw']
        assert r['live']is None or r['live']==r['prior']
        w=q['window']
        wide=direct(g,i,'wide',w['start'],w['stop'])
        assert test(row['prior'],fill(baseline(q),wide))==row['prior'] if r['live'] else test(row['prior'],fill(baseline(q),wide))is None
    methods=['prior','arc','bridge','live']+[f'fill{j}'for j in range(20)]
    refs=evaluate(rows,methods)
    for k in methods:
        scores,o=result(rows,refs,k)
        assert scores['match']==34 and o['H']==14 and o['L']==(4 if k=='prior'else 0)
        if not k.startswith('fill'):print(k,dict(scores),dict(o),sum(bool(r[k])for r in rows),len(group(rows,k)))
    print('loose',cp(0,5),'matched',cp(34,39))
    for name,prefix in [('stress','gap'),('blackout','gap'),('blackout','fill')]:
        score=a.read(P/(name+'.score.json'))
        print(name,prefix,Counter(score['reach'][prefix+str(j)].get('L',0) for j in range(20)))
    n=0
    for g,count in dict(N=118,D=109,W=173,A=289,S=217,Q=131).items():
        for i in range(count):
            o=a.zipped(P/'numeric'/g/f'{i:03}.json.gz')
            assert len(o['rows'])==o['meta']['end']-o['meta']['start']
            n+=len(o['rows'])
        if g in 'WASQ':
            records=a.read(P/f'{g}-check.json')
            assert len(records)==count
            print(g,count,sum(r['onset']is not None for r in records),*[sum(r[k][1] for r in records)for k in ('ball','pose','both','early','late')])
    assert n==83820
    print('Verified',n,'frame evaluations and all 20 live selector challenges.')
