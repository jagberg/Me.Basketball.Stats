"""Turn a play-by-play into a box score and compare it with the private sheet: score.py SHEET.json EVENTS.jsonl...
Counting rules only. Nothing here reads the sheet until the box score is finished."""
import json,sys
from pathlib import Path
C='PTS OREB DREB AST STL BLK FGM FGA 3PM 3PA FTM FTA TOV'.split()

def box(ev,team='W'):
    b={}
    def add(who,**k):
        for w in {who,'team'}:
            r=b.setdefault(w,dict.fromkeys(C,0))
            for a,v in k.items():r[a]+=v
    for e in ev:
        if e['team']!=team:continue
        w=str(e.get('who')) if e.get('who') is not None else '?';k=e['type']
        if k=='shot':
            three=e.get('value')==3;m=bool(e['made']);add(w,FGA=1,FGM=m,PTS=m*(3 if three else 2),**({'3PA':1,'3PM':m} if three else {}))
            if m and e.get('assist') is not None:add(str(e['assist']),AST=1)
        elif k=='ft':
            add(w,FTA=1,FTM=bool(e['made']),PTS=bool(e['made']))
            if e.get('assist') is not None:add(str(e['assist']),AST=1)
        elif k=='rebound':add(w,**{'OREB' if e['kind']=='off' else 'DREB':1})
        elif k in('turnover','steal','block'):add(w,**{dict(turnover='TOV',steal='STL',block='BLK')[k]:1})
    return b

def close(a,s):return abs(a-s)<=max(1,.1*s)
def line(name,a,s):
    m=lambda x,y:'' if y is None else '=' if x==y else '~' if close(x,y) else 'X'
    return f"{name:>5} "+' '.join(f"{x:>4}/{'-' if y is None else y:<3}{m(x,y):1}" for x,y in zip(a,s))

def main(sheet,files):
    ev=sorted((json.loads(l) for f in files for l in Path(f).read_text().splitlines() if l.strip()),key=lambda e:e['t']);W=box(ev);M=box(ev,'M');S=json.loads(Path(sheet).read_text())
    print('      '+' '.join(f'{c:>8} ' for c in C));t=[W['team'][c] for c in C];print(line('team',t,S['team']))
    for p,s in S['players'].items():print(line(p,[W.get(p,dict.fromkeys(C,0))[c] for c in C],s))
    if '?' in W:print('    ? ',{k:v for k,v in W['?'].items() if v})
    e=sum(a==s for a,s in zip(t,S['team']));n=sum(close(a,s) for a,s in zip(t,S['team']))
    print(f"team: {e} of 13 exact, {n} of 13 close; other team {M['team']['PTS']}/{S['stretches']['theirs'][-1]} points; {len(ev)} plays")
    return ev,W

if __name__=='__main__':main(sys.argv[1],sys.argv[2:])
