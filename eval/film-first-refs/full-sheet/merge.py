"""Fold a second look into a first read, by rule and without a sheet: merge.py SECOND.jsonl[,SECOND...] OUT.jsonl READ.jsonl...
Where the second look is at least 0.5 sure it decides: assist on a make, who lost the ball, first toucher for a steal, block, rebounder.
It never adds or drops a shot, because the first read followed the whole possession and the second saw one moment."""
import json,sys
from pathlib import Path
R=lambda fs:sorted((json.loads(l) for f in fs for l in Path(f).read_text().splitlines() if l.strip()),key=lambda e:e['t'])
def num(s):
    d=''.join(c for c in s if c.isdigit());return int(d) if d else None
def near(ev,t,kinds,team=None,reach=2.5):
    c=[e for e in ev if e['type'] in kinds and abs(e['t']-t)<=reach and team in(None,e['team'])]
    return min(c,key=lambda e:abs(e['t']-t)) if c else None
def merge(ev,second,sure=.5):
    ev=[dict(e) for e in ev];log=[]
    def put(e,k,v):
        if e and e.get(k)!=v:log.append((e['t'],e['team'],e['type'],k,e.get(k),v));e[k]=v
    for s in second:
        if s.get('sure',0)<sure:continue
        t=s['t']
        if s['kind']=='shot' and s.get('made') and s.get('assist') is not None:
            e=near(ev,t,['shot'],(s.get('shooter') or 'W')[0])
            if e and e['made']:put(e,'assist',num(s['last_passer']) if s['assist'] and s.get('last_passer') else None)
        if s['kind']=='turnover' and s.get('team_lost') in('W','M'):
            a=s['team_lost'];b='M' if a=='W' else 'W';e=near(ev,t,['turnover'],a)
            if e and s.get('lost_by') is not None:put(e,'who',int(s['lost_by']))
            f=s.get('first_touch_by');st=near(ev,t,['steal'],b)
            if st and f and f[0]==b and num(f) is not None:put(st,'who',num(f))
        if s['kind']=='rebound' and s.get('rebound_by'):
            e=near(ev,t,['rebound'],s['rebound_by'][0])
            if e:put(e,'who',num(s['rebound_by']))
    return ev,log
if __name__=='__main__':
    if len(sys.argv)<3:
        r=[{'t':1,'team':'W','type':'shot','who':8,'made':True,'value':2,'assist':None},{'t':9,'team':'M','type':'turnover','who':5},{'t':9.4,'team':'W','type':'steal','who':3}]
        o,l=merge(r,[{'t':1,'kind':'shot','shooter':'W8','made':True,'assist':True,'last_passer':'W5','sure':.9},{'t':9,'kind':'turnover','team_lost':'M','lost_by':20,'first_touch_by':'W15','sure':.5},{'t':9,'kind':'turnover','team_lost':'M','lost_by':1,'sure':.4}])
        assert (o[0]['assist'],o[1]['who'],o[2]['who'])==(5,20,15) and len(l)==3 and r[0]['assist'] is None;print('ok')
    else:
        o,l=merge(R(sys.argv[3:]),R(sys.argv[1].split(',')));Path(sys.argv[2]).write_text('\n'.join(map(json.dumps,o))+'\n')
        for x in l:print(*x)
