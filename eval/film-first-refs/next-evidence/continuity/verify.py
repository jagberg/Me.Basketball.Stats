"""Self-checks on the cached exploratory measurement. No production writes."""
from pathlib import Path
import json,sys,hashlib
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from judge import evaluate,summary
from pair import combine

def read(name):return json.loads((P/(name+'.json')).read_text())

def verify():
    assert __debug__
    inputs=[read(n)for n in ('guard-consensus-split-wide-center','carry-split','carry-wide','carry-center')]
    pair=read('pair')
    assert pair==combine(inputs)
    rows=read('perturb')
    assert len(rows)==227
    assert all(r['original']==p['short_carry_joint'] and r['window']==p['window']for r,p in zip(rows,pair,strict=True))
    modes=list(rows[0])[2:]
    table=evaluate(rows,modes)
    assert table==read('perturb.score')['detail']
    summary_all={m:summary(rows,table,m)for m in modes}
    assert summary_all==read('perturb.score')['summary']
    for k,v in [('base',[4,11,11]),('sparse',[5,11,11]),('original',[6,11,13])]:
        assert [summary_all[k][s]['match'] for s in table]==v
    changed=0
    for group,items in table.items():
        for a in items:
            before=a['scores']['base']
            after=a['scores']['original']
            if before!=after:
                assert after=='match'
                changed+=1
                print(group,a['g'],a['contact'],before,after)
            if group=='original' and a['g']=='D' and before=='match':
                assert all(x=='match' for x in a['scores'].values())
    assert changed==4
    for key in ['x-60','x60','t-8','t8']:
        assert not any(x['scores'][key]=='match' and x['scores']['base']!='match' for cases in table.values()for x in cases)
    print('Reproduced 227 windows and four development changes. All three December target matches retained.')
if __name__=='__main__':verify()
