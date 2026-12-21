"""Late join to previous immutable review sets, using their existing scorers."""
from pathlib import Path
import sys,json
from collections import Counter
P=Path(__file__).resolve().parent
C=P.parent/'continuity'
sys.path.insert(0,str(C))
from judge import evaluate,summary
from timing import read

def grade(path):
    rows=json.loads(path.read_bytes())
    assert len(rows)==227
    methods=[k for k in rows[0]if k not in ('g','window')]
    table=evaluate(rows,methods)
    reference=json.loads((C/'pair.score.json').read_bytes())['detail']
    for group,items in table.items():
        for x,y in zip(items,reference[group],strict=True):
            assert (x['g'],x['contact'],x['scores']['previous'])==(y['g'],y['contact'],y['scores']['short_carry_joint'])
    scores={k:summary(rows,table,k)for k in methods}
    seen={g:[r for r in rows if r['g']==g]for g in 'ND'}
    reach={k:Counter()for k in methods}
    for item in read():
        p=item['proposal']
        row=seen[p['g']][p['i']]
        assert 0<=p['t']-row['window']['start']<91
        for k in methods:
            if row[k] and -3<=row[k]['frame']-p['t']<=10:reach[k][item['s']]+=1
    print('method, count, matches/wrong/mistimed/unresolved/withheld/unsupported for 7,16,16, then H/L/U/X')
    for k,v in scores.items():
        print(k,v['all'],*['/'.join(str(v[s].get(z,0))for z in ('match','wrong_body','outside_time','unresolved_body','abstain','unsupported')) for s in table], '/'.join(str(reach[k][z])for z in 'HLUX'))
    path.with_suffix('.score.json').write_text(json.dumps(dict(scores=scores,detail=table,reach=reach),indent=1))
if __name__=='__main__':grade(P/sys.argv[1])
