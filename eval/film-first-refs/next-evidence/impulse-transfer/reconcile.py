"""Reconsider an onset only on conflicting physical evidence."""
from pathlib import Path
import sys,json
from statistics import median
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from contacts import a,baseline,falling

def compare(path,prior,catch,corner):
    late=overlap=None
    if prior and catch:
        t=prior['frame']
        h=median(v[2] for v in prior['body'].values())
        if t+5<catch['frame']<=t+35 and falling(path,t,h):
            trough=max((u for u in path if t<=u<=catch['frame']),key=lambda u:path[u][1])
            if t<trough<catch['frame'] and path[trough][1]-path[catch['frame']][1]>=.2*h:late=catch
        if abs(t-catch['frame'])<=4 and a.agree(catch,corner)and catch['observed']>prior['observed']:
            overlap=catch
    return late,overlap

def main(mode):
    source=a.read(P/(mode+'.json'))
    rows=[]
    for (g,i,q,row),trial in zip(a.inputs(),source,strict=True):
        assert row['window']==trial['window']
        for kind in ['real','left','right','early','late']:
            later,same=compare(baseline(q),row['previous'],trial[kind+'_wrist_pair'],trial[kind+'_corner_pair'])
            if kind=='real':
                row['recovery']=later or row['previous']
                row['concurrent']=same or row['previous']
            row[kind]=later or same or row['previous']
        rows.append(row)
    (P/('review-'+mode+'.json')).write_text(json.dumps(rows,separators=(',',':')))

if __name__=='__main__':main(sys.argv[1])
