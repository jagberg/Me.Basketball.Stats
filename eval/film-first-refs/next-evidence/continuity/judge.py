"""Offline grading of previously exported proposals. Never imported during extraction."""
from collections import Counter
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
F=P.parents[1]
sys.path.insert(0,str(F.parents[1]/'checks'))
import score_first_control as fc

sheets={'original':F.parents[1]/'checks/first-control-film.json',
        'anchor':F/'number-anchor-marks.json','paired':F/'control-contact/paired/blind-marks.json'}

def score(row,p):
    if not p:return 'abstain'
    if not row['recipient']:return 'unsupported'
    ref={k:{round(m[0]*25):[*m[k+2],row['height'][k]] for m in row['marks'] if m[k+2]} for k in range(len(row['players']))}
    tr={int(f):v for f,v in p['body'].items()}
    return fc.classify(dict(frame=p['frame'],last=p['last'],track=0),{0:tr},row,ref)['verdict']

def evaluate(rows,methods):
    table={}
    for group,path in sheets.items():
        entries=[]
        for r in json.loads(path.read_text())['windows']:
            g={'29Nov':'N','06Dec':'D'}[r['game']]
            rec=min((q for q in rows if q['g']==g),key=lambda q:abs(q['window']['contact']-r['contact']))
            w=rec['window']
            if w['rim_x']!=r['rim'] or abs(w['contact']-r['contact'])>1.5:
                assert group=='original' and not r['recipient']
                continue
            if group!='original':assert w['contact']==r['contact']
            entries.append(dict(g=g,contact=w['contact'],event=r.get('event'),known=bool(r['recipient']),
                                scores={k:score(r,rec[k]) for k in methods}))
        table[group]=entries
    return table

def summary(rows,table,method):
    stats={'all':sum(bool(x[method]) for x in rows)}
    for group,items in table.items():
        cats=Counter(x['scores'][method] for x in items if x['known'])
        cats['unsupported']=sum(x['scores'][method]=='unsupported' for x in items)
        stats[group]=dict(cats)
    return stats

if __name__=='__main__':
    path=P/sys.argv[1]
    rows=json.loads(path.read_text())
    assert len(rows)==227
    methods=[k for k in rows[0] if k not in ('g','window')]
    table=evaluate(rows,methods)
    result={k:summary(rows,table,k) for k in methods}
    assert result['base']['all']==88 and result['base']['original']['match']==4
    assert result['sparse']['all']==101 and result['sparse']['original']['match']==5
    with path.with_suffix('.score.json').open('w')as f:json.dump(dict(summary=result,detail=table),f,indent=1)
    for k,v in result.items():
        print(k,v['all'],*[','.join(str(v[group].get(cat,0)) for cat in ('match','wrong_body','outside_time','unresolved_body','abstain','unsupported')) for group in sheets])
