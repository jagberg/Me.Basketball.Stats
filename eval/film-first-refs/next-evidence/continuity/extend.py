"""Audit the union of primary proposals and the saved anonymous retry."""
from pathlib import Path
import json,sys
from collections import Counter
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from assess_paths import reviews,HOME
from paths import combine

def run():
    retry=json.loads((HOME/'adaptive.json').read_text())['rows']
    old=json.loads((HOME/'automatic.json').read_text())['rows']
    origins={r['t'] for r in old if r['source']=='detector' and r['ordered']=='unknown' and not r['crossing_pairs']}
    assert len(retry)==105
    assert all(r['origin'] in origins and r['offset'] in (2,4,6) and r['t']==r['origin']+r['offset']for r in retry)
    report={}
    for mode in ['0','140']:
        primary=json.loads((P/f'W{mode}-late.json').read_text())
        cases=[(r['t'],r['new'])for r in primary]+[(r['t'],r['supported'])for r in retry]
        assert len(cases)==278
        print(mode,Counter(label for t,label in cases))
        out=[]
        for t,expected in reviews()+[(202,'unknown')]:
            nearby=sorted((abs(u-t),u,label)for u,label in cases if abs(t-u)<=2)
            exact=nearby[0] if nearby else None
            conflict=combine([k for _,u,k in nearby])=='conflict'
            out.append(dict(t=t,expected=expected,nearest=exact,conflict=conflict))
            print(t,expected,exact,conflict)
        report[mode]=out
    (P/'retry-score.json').write_text(json.dumps(report,indent=1))

if __name__=='__main__':run()
