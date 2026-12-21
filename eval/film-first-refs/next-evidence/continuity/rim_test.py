from pathlib import Path
from collections import Counter
import json,sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from paths import rows,near,cue,combine
from deflection import resolve
from transfer import HOME,INPUT

def compute(d):
    m=d['meta']
    start=m['start']
    raw=[p for j,boxes in enumerate(d['rows'])for p in near(m,start+j,boxes)]
    out={}
    for size in (45,91):
        hits=[p for p in raw if p[0]-start<size]
        old=combine([cue([p for p in hits if p[0]%2==ph])for ph in (0,1)])
        out[str(size)]=old
        out[str(size)+'turn']=resolve(hits,old)
    return out

def native(g,offset):
    pred=[compute(d)for d in rows(g,offset)]
    assert len(pred)==INPUT[g][2]
    first=json.loads((P/f'{g}{offset}-paths.json').read_text())
    assert [x['45'] for x in pred]==[x['combined'] for x in first]
    (P/f'{g}{offset}-turn.json').write_text(json.dumps(pred))
    for k in pred[0]:print(g,offset,k,Counter(x[k] for x in pred))
    if g=='W':
        from assess_paths import reviews
        for t,expected in reviews():
            i=min(range(len(first)),key=lambda j:abs(first[j]['t']-t))
            if abs(first[i]['t']-t)>2:print(t,'not reached');continue
            print(t,expected,*pred[i].values())

def historical():
    for g,file in [('S','spars-probe'),('Q','carom-transfer')]:
        data=json.loads((HOME/(file+'.json')).read_text())
        outcomes=[(cue(r['hits']),resolve(r['hits'],cue(r['hits']))) for r in data['raw']]
        if g=='S':
            src=json.loads((HOME.parents[1]/'run163-S/analysis.json').read_text())
            events=[e for e in src['events'] if e['type'] in ('FG','FT') and e['status'] in ('Confirmed','Probable')]
            assert all(e['rim']==r['t']for e,r in zip(events,data['raw'],strict=True))
            expected=[e['made']for e in events]
        else:
            expected=[e['film_expected']=='make'for e in data['comparison_rows']]
        assert len(expected)==len(outcomes)==12
        for i in (0,1):
            print(g,i,Counter('unknown' if r[i]=='unknown' else 'agree' if (r[i]=='passage_hint')==y else 'conflict'
                              for r,y in zip(outcomes,expected)))
if __name__=='__main__':
    historical()
    for case in sys.argv[1:]:native(case[0],int(case[1:]))
