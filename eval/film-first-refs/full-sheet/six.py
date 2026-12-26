"""Version 6, three rules on top of version 4 (or 5 where a scoreboard is in the film): six.py EVENTS.jsonl SECOND[,..] OUT.jsonl
1 An assist needs the shooter to have held the ball HOLD seconds or less (second look; no second look, no change).
2 A block needs BLOCK confidence or more.
3 Both teams have the same number of possessions, so W's turnovers are what balances them. Too many listed: the least sure go. Too few: unnamed ones are added, so the team total is right but nobody is charged.
Reads no sheet. ponytail: balances W only; do the same for M if their box score is ever wanted."""
import json,sys
from pathlib import Path
import score
from gaps import R
HOLD,BLOCK,FT=2,.8,.44
def six(ev,look):
    out=[];log=[]
    for e in ev:
        if e['type']=='block' and e.get('sure',1)<BLOCK:log.append(f"block at {e['t']} dropped");continue
        if e['type']=='shot' and e.get('assist') is not None:
            s=next((s for s in look if s['kind']=='shot' and abs(s['t']-e['t'])<=2.5),None)
            if s and (s.get('seconds_held') or 0)>HOLD:e={**e,'assist':None};log.append(f"assist at {e['t']} dropped, held {s['seconds_held']} s")
        out.append(e)
    b={w:score.box(out,w)['team'] for w in 'WM'};use=lambda x:x['FGA']-x['OREB']+FT*x['FTA']
    want=max(0,round(use(b['M'])+b['M']['TOV']-use(b['W'])));have=sorted((e for e in out if e['type']=='turnover' and e['team']=='W'),key=lambda e:e.get('sure',1))
    log.append(f'turnovers {len(have)} listed, {want} balance')
    drop=have[:max(0,len(have)-want)];out=[e for e in out if not any(e is d for d in drop)]
    out+=[{'t':ev[-1]['t'],'team':'W','type':'turnover','who':None,'kind':'balance','sure':.5,'why':'added so that possessions balance'} for _ in range(want-len(have))]
    return out,log
if __name__=='__main__':
    if len(sys.argv)<4:
        S=lambda t,w,**k:{'t':t,'team':w,'type':'shot','who':1,'made':True,'value':2,'sure':.9,**k};T=lambda t,w,s:{'t':t,'team':w,'type':'turnover','who':2,'sure':s}
        o,_=six([S(1,'W',assist=5),S(20,'M'),S(30,'W',assist=5),S(40,'M'),S(60,'M')],[{'kind':'shot','t':1,'seconds_held':3},{'kind':'shot','t':30,'seconds_held':1}])
        assert [e.get('assist') for e in o if e['team']=='W']==[None,5,None] and score.box(o)['team']['TOV']==1
        o,_=six([S(1,'W'),T(10,'W',.9),T(12,'W',.4),S(20,'M'),S(30,'M')],[]);assert [e['sure'] for e in o if e['type']=='turnover']==[.9];print('ok')
    else:
        ev,log=six(R([sys.argv[1]]),R(sys.argv[2].split(',')));Path(sys.argv[3]).write_text('\n'.join(map(json.dumps,ev))+'\n');print('\n'.join(log))
