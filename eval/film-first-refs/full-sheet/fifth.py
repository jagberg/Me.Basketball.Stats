"""Version 5 merge: fifth.py EVENTS.jsonl BOARD.jsonl FIFTH[,..] OUT.jsonl
In each stretch boards.py listed, the fifth look's shots and free throws of that team replace the listed ones, but only if they add up to the board there. Everything else stays."""
import json,sys
from pathlib import Path
from boards import R,check
from gaps import say
val=lambda e:((e.get('value') or 2) if e['type']=='shot' else 1) if e.get('made') and e['type'] in('shot','ft') else 0
def fifth(ev,found,board):
    log=[]
    for team,a,b,d in check(ev,board):
        c=next((f for f in found if f['type']=='checked' and f['team']==team and abs(f['t']-a)<=1.1 and abs(f['end']-b)<=1),None)
        if c is None or c['board']!=c['found']:log.append(f'kept {team} {a:.0f}-{b:.0f}: not settled');continue
        IN=lambda e:e['team']==team and e['type'] in('shot','ft') and a<e['t']<=b
        old=[e for e in ev if IN(e)];new=[e for e in found if IN(e)];gain=sum(map(val,new))-sum(map(val,old))
        if gain!=d:log.append(f'kept {team} {a:.0f}-{b:.0f}: change {gain:+d}, board needs {d:+d}');continue
        ev=[e for e in ev if e not in old]+new;log.append(f'{team} {a:.0f}-{b:.0f} {d:+d}: '+'; '.join(map(say,old))+'  =>  '+'; '.join(map(say,new)))
        shots=[e for e in new if e['type']=='shot' and e['made']]
        ev=[e for e in ev if not(e['type']=='rebound' and any(0<=e['t']-s['t']<=2 for s in shots) and not any(o['type']=='shot' and not o['made'] and 0<=e['t']-o['t']<=4 for o in ev))]
        for e in found:
            if e['type']=='rebound' and a<e['t']<=b+4 and not any(o['type']=='rebound' and abs(o['t']-e['t'])<=3 for o in ev) and any(o['type']=='shot' and not o['made'] and 0<=e['t']-o['t']<=4 for o in new):ev.append(e)
    return sorted(ev,key=lambda e:e['t']),log
if __name__=='__main__':
    if len(sys.argv)<4:
        S=lambda t,team,m,v=2:{'t':t,'team':team,'type':'shot','who':1,'made':m,'value':v,'sure':.9}
        ev=[S(10,'W',True),S(50,'W',False),{'t':51,'team':'M','type':'rebound','who':3,'kind':'def','sure':.9}];b=lambda t,l:{'t':t,'light':l,'dark':0,'sure':.9};bd=[b(20,2),b(70,5),b(90,5)]
        o,l=fifth(ev,[S(50,'W',True,3),{'t':20,'type':'checked','team':'W','end':70,'board':3,'found':3}],bd);assert sum(map(val,o))==5 and not [e for e in o if e['type']=='rebound'],l
        o,l=fifth(ev,[S(50,'W',True,2),{'t':20,'type':'checked','team':'W','end':70,'board':3,'found':2}],bd);assert sum(map(val,o))==2;print('ok')
    else:
        ev,l=fifth(R([sys.argv[1]]),R(sys.argv[3].split(',')),R([sys.argv[2]]));Path(sys.argv[4]).write_text('\n'.join(map(json.dumps,ev))+'\n');print('\n'.join(l))
