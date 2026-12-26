"""The wider second-look rule declared in plan.md: wide.py SECOND.jsonl[,SECOND...] OUT.jsonl READ.jsonl...
Runs merge.py first. Then, where the second look is at least 0.7 sure about a shot at the same moment, it may change made, value and shooter,
and a block. A made shot that becomes a miss loses its assist. It still never adds or drops a shot."""
import json,sys
from pathlib import Path
import merge
def wide(ev,second,sure=.7):
    ev,log=merge.merge(ev,second)
    for s in second:
        w=s.get('shooter')
        if s.get('sure',0)<sure or not w or s.get('made') is None:continue
        e=merge.near(ev,s['t'],['shot'],w[0])
        if not e:continue
        for k,v in(('made',s['made']),('value',s.get('value')),('who',merge.num(w))):
            if v is not None and e.get(k)!=v:log.append((e['t'],e['team'],'shot',k,e.get(k),v));e[k]=v
        if not e['made']:e['assist']=None
        elif s.get('assist') is not None:e['assist']=merge.num(s['last_passer']) if s['assist'] and s.get('last_passer') else None
    return ev,log
if __name__=='__main__':
    if len(sys.argv)<3:
        r=[{'t':1,'team':'W','type':'shot','who':50,'made':True,'value':3,'assist':3}]
        assert wide(r,[{'t':1.2,'kind':'shot','shooter':'W8','made':False,'value':2,'sure':.8}])[0][0]=={'t':1,'team':'W','type':'shot','who':8,'made':False,'value':2,'assist':None}
        assert wide(r,[{'t':1.2,'kind':'shot','shooter':'W8','made':False,'value':2,'sure':.6}])[0]==r;print('ok')
    else:
        o,l=wide(merge.R(sys.argv[3:]),merge.R(sys.argv[1].split(',')));Path(sys.argv[2]).write_text('\n'.join(map(json.dumps,o))+'\n')
        for x in l:print(*x)
