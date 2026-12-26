"""Version 4, holes in the play list. No sheet is read.
gaps.py list EVENTS.jsonl            stretches to look at again: possession does not add up, or nothing is written for over 24 s
gaps.py fill EVENTS.jsonl FOURTH[,..] OUT.jsonl   add what the fourth look found there"""
import json,sys
from pathlib import Path
from chain import gaps,clock
R=lambda fs:sorted((json.loads(l) for f in fs for l in Path(f).read_text().splitlines() if l.strip()),key=lambda e:e['t'])
def say(e):
    m={True:'made',False:'missed'}.get(e.get('made'),'') if e['type'] in('shot','ft') else e.get('kind') or ''
    return f"{clock(e['t'])} {e['team']}{e['who'] if e.get('who') is not None else ' (number not known)'} {e['type']} {m}".strip()
def holes(ev,silent=24):
    a,b=max(zip(ev,ev[1:]),key=lambda p:p[1]['t']-p[0]['t']);half=(a['t']+b['t'])/2
    H=[(x,y) for x,y,_ in gaps(ev,(half,))]+[(p['t'],q['t']) for p,q in zip(ev,ev[1:]) if q['t']-p['t']>silent and not p['t']<half<q['t']]
    out=[]
    for x,y in sorted(set(H)):
        if out and x<out[-1][1]:out[-1]=(out[-1][0],max(y,out[-1][1]))
        else:out.append((x,y))
    return out
def fill(ev,found,sure=.5):
    H=holes(ev);new=[]
    for e in found:
        if e['type'] not in('shot','ft','rebound','turnover','steal','block') or e.get('sure',0)<sure:continue
        if not any(a-1<=e['t']<=b+1 for a,b in H):continue
        if any(o['type']==e['type'] and o['team']==e['team'] and abs(o['t']-e['t'])<=(1 if e['type']=='ft' else 3) for o in ev+new):continue
        new.append(e)
    return sorted(ev+new,key=lambda e:e['t']),new
if __name__=='__main__':
    if sys.argv[1:2]==['list']:
        ev=R(sys.argv[2:])
        for a,b in holes(ev):
            print(f"{a:.1f} to {b:.1f} | before: {say(max((e for e in ev if e['t']<=a),key=lambda e:e['t']))} | after: {say(next(e for e in ev if e['t']>=b))}")
    elif sys.argv[1:2]==['fill']:
        ev,new=fill(R([sys.argv[2]]),R(sys.argv[3].split(',')));Path(sys.argv[4]).write_text('\n'.join(map(json.dumps,ev))+'\n')
        for e in new:print('added',say(e),e.get('sure'),e.get('why','')[:90])
    else:
        S=lambda t,team,m:{'t':t,'team':team,'type':'shot','who':1,'made':m,'value':2,'sure':.9}
        ev=[S(0,'W',True),S(10,'M',True),S(40,'M',True),S(50,'W',True),S(400,'M',True),S(410,'W',True)]
        assert holes(ev)==[(10,40)];o,n=fill(ev,[S(25,'W',True),S(41,'M',True),S(200,'W',True),{**S(30,'W',True),'sure':.3}]);assert [e['t'] for e in n]==[25];print('ok')
