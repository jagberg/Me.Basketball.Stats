"""Version 5, only where a scoreboard is in the film: boards.py list EVENTS.jsonl BOARD.jsonl
Between two readings the board and the play list must rise by the same points. Prints each stretch where they do not. The board lags a basket by up to LAG seconds.
Which side of the board is W is worked out from the plays: the way round that leaves fewer disagreements."""
import json,sys
from pathlib import Path
from gaps import R,say,clock
LAG=12
def pts(ev,team,t):return sum((e.get('value') or 2) if e['type']=='shot' else 1 for e in ev if e['team']==team and e.get('made') and e['type'] in('shot','ft') and e['t']<=t)
def walk(ev,board,side,sure):
    """Walk the readings. A stretch is settled when the count equals the board at some moment in the last LAG seconds before a reading."""
    out=[]
    for team,k in side:
        B=[b for b in board if b.get(k) is not None and b.get('sure',0)>=sure];off=0;last=0
        for b in B:
            d=next((d for d in range(0,LAG+1) if pts(ev,team,b['t']-d)+off==b[k]),None)
            if d is not None:last=b['t']-d;continue          # plays up to here are on the board
            nxt=next((c for c in B if c['t']>b['t']+LAG),None)
            if nxt is not None and nxt[k]<b[k]:continue          # a misread or a corrected board
            d=b[k]-(pts(ev,team,b['t'])+off)
            if d<0:d=b[k]-(pts(ev,team,b['t']-LAG)+off)
            out.append((team,last,b['t'],d));off+=d;last=b['t']
    return sorted(out,key=lambda x:x[1])
SIDES=((('W','light'),('M','dark')),(('W','dark'),('M','light')))
def sides(ev,board,sure=.6):return min(SIDES,key=lambda s:sum(abs(x[3]) for x in walk(ev,board,s,sure)))
def check(ev,board,sure=.6):return walk(ev,board,sides(ev,board,sure),sure)
if __name__=='__main__':
    if len(sys.argv)<3:
        S=lambda t,team,v:{'t':t,'team':team,'type':'shot','who':1,'made':True,'value':v,'sure':.9}
        ev=[S(10,'W',2),S(50,'W',3),S(60,'M',2)];b=lambda t,l,d:{'t':t,'light':l,'dark':d,'sure':.9}
        assert check(ev,[b(20,2,0),b(52,2,0),b(65,5,0),b(80,5,2)])==[]
        assert check(ev,[b(20,2,0),b(70,7,2),b(90,7,2)])==[('W',20,70,2)]
        assert check(ev,[b(20,2,0),b(30,8,0),b(70,5,2)])==[]
        assert check(ev,[b(20,0,2),b(52,0,2),b(65,0,5),b(80,2,5)])==[];print('ok')
    else:
        ev,bd=R([sys.argv[2]]),R([sys.argv[3]])
        print(sides(ev,bd))
        for team,a,b,d in check(ev,bd):
            print(f"{team} {a:.1f} to {b:.1f} | board says {d:+d} points for {team} against the list | listed there: "+('; '.join(say(e) for e in ev if a<e['t']<=b and e['team']==team and e['type'] in('shot','ft')) or 'nothing'))
