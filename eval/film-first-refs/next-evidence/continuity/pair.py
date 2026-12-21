"""Compare agreement on a short, physically supported carry with agreement at approach."""
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from guard import guard
from consensus import agree

def pair(votes):
    return next((p for i,p in enumerate(votes)if any(agree(p,q) for q in votes[i+1:])),None)

def combine(inputs):
    rows=[]
    for a,*views in zip(*inputs,strict=True):
        assert all(v['window']==a['window'] and v['base']==a['base'] for v in views)
        row={k:a[k]for k in ('g','window','base','sparse','split_guard')}
        base=a['base']
        for key in ('short_close','short_carry','long_close','long_carry','shift_close','late_close'):
            aligned=pair([v[key]for v in views])
            row[key]=aligned
            row[key+'_alone']=guard(base,aligned) if base else None
            row[key+'_joint']=guard(a['split_guard'],aligned) if base and base==a['split_guard'] else a['split_guard']
        rows.append(row)
    return rows

if __name__=='__main__':
    files=['guard-consensus-split-wide-center']+['carry-'+v for v in ('split','wide','center')]
    inputs=[json.loads((P/(f+'.json')).read_text()) for f in files]
    results=combine(inputs)
    assert len(results)==227
    (P/'pair.json').write_text(json.dumps(results,separators=(',',':')))
