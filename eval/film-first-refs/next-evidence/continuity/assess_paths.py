"""Join judgement only after all automatic hints have been written."""
import sys,json
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from paths import combine
from transfer import HOME

def reviews():
    notes=json.loads((HOME/'film-notes.json').read_text())['events']
    samples=[]
    for n in notes:
        if n.get('shot') is not False and 'shooter' not in n:continue
        t=n['cue'][-1]
        if t==202:t=207
        samples.append((t,'unknown' if n.get('shot') is False else 'passage_hint' if n['made'] else 'carom_hint'))
    assert len(samples)==12 and sum(v=='unknown' for t,v in samples)==4
    return samples

def judge(g,offsets):
    tables={o:json.loads((P/f'{g}{o}-paths.json').read_text()) for o in offsets}
    stats={}
    for o,data in tables.items():
        stats[o]=dict(n=len(data),ball_frames=sum(x['ball_frames'] for x in data),
                     near=sum(bool(x['hit_frames'])for x in data),
                     anchors=sum(bool(x['approaches'])for x in data),
                     chains={str(n):sum(len(x['path'])>=n for x in data) for n in (6,12,25)},
                     phase={k:Counter(x[k] for x in data)for k in ('even','odd','combined')},
                     seconds=sum(x['seconds'] for x in data))
    labels=[]
    if g=='W':
        first=next(iter(tables.values()))
        used=set()
        for t,expected in reviews():
            i=min(range(len(first)),key=lambda j:abs(first[j]['t']-t))
            if abs(first[i]['t']-t)>2:
                labels.append(dict(t=t,expected=expected,nearest=None))
                continue
            assert i not in used
            used.add(i)
            assert all(a[i]['t']==first[i]['t'] for a in tables.values())
            predictions={o:a[i]['combined']for o,a in tables.items()}
            labels.append(dict(t=t,expected=expected,nearest=first[i]['t'],by_view=predictions,combined=combine(predictions.values())))
    return dict(stats=stats,labels=labels)

if __name__=='__main__':
    for g in sys.argv[1]:
        report=judge(g,sys.argv[2:])
        (P/f'{g}-evaluation.json').write_text(json.dumps(report,indent=1))
        print(report['stats'])
        for row in report['labels']:print(row['t'],row['expected'],row['nearest'],row.get('combined'))
