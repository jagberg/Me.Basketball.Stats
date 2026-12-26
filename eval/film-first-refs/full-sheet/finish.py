"""Version 3, all rules, no sheet: finish.py SECOND[,..] THIRD[,..] OUT.jsonl READ.jsonl...
1 Two readers meet at a join: the same play by the same player within 1.5 s in two different files is one play.
2 wide.py folds in the second look.
3 No rebound follows a basket or a whistle: a rebound goes if its shot is now a make, or the second look says nobody rebounded. A make that became a miss gains the rebound the second look saw.
4 Third look: a touch on a shot going up that missed is a block. A shot it is 0.7 sure about may change between make and miss.
5 Free-throw assist (international rule): the passer gets an assist if the receiver went straight to the shot, was fouled on it and made a free throw.
6 (version 4) One team cannot score twice within 4 s: the shot the first read called a miss stays a miss."""
import json,sys
from pathlib import Path
import merge,wide
def joined(files):
    out=[]
    for i,f in enumerate(files):
        for e in merge.R([f]):
            if not any(o['_']!=i and all(o.get(k)==e.get(k) for k in('type','team','who')) and abs(o['t']-e['t'])<=1.5 for o in out):out.append({**e,'_':i})
    return sorted(({k:v for k,v in e.items() if k!='_'} for e in out),key=lambda e:e['t'])
def after(ev,t):
    """The rebound that belongs to the shot at t: before the next shot, within 4 s."""
    n=min((e['t'] for e in ev if e['type'] in('shot','ft') and e['t']>t),default=1e9)
    return [e for e in ev if e['type']=='rebound' and t<=e['t']<=min(n,t+4)]
def tidy(ev,was,looks,sure=.7):
    for e in [e for e in ev if e['type']=='shot']:
        old=was.get((e['t'],e['team']))
        if old is None or bool(old)==bool(e['made']):continue
        if e['made']:
            for r in after(ev,e['t']):ev.remove(r)
        elif not after(ev,e['t']):
            s=next((s for s in looks if abs(s['t']-e['t'])<=2.5 and s.get('made') is False and s.get('sure',0)>=sure),{});b=s.get('rebound_by') or s.get('next_by')
            if b:ev.append({'t':e['t']+.5,'team':b[0],'type':'rebound','who':merge.num(b),'kind':'off' if b[0]==e['team'] else 'def','sure':s['sure']})
    return sorted(ev,key=lambda e:e['t'])
def twice(ev,was):
    S=[e for e in ev if e['type']=='shot']
    for a,b in zip(S,S[1:]):
        if a['team']==b['team'] and a['made'] and b['made'] and b['t']-a['t']<=4:
            for e in (a,b):
                if was.get((e['t'],e['team'])) is False:e['made']=False;break
def finish(files,second,third):
    base=joined(files);ev,_=wide.wide(base,second);was={(e['t'],e['team']):e['made'] for e in base if e['type']=='shot'}
    for s in second:
        if s.get('sure',0)>=.5 and not s.get('rebound_by') and s['kind'] in('other','nothing'):
            r=merge.near(ev,s['t'],['rebound'],reach=.6)
            if r:ev.remove(r)
    for s in third:
        if s['kind']=='close':
            e=merge.near(ev,s['t'],['shot'],'M',1.5)
            if e and s.get('made') is not None and s['sure']>=.7:e['made']=s['made']
            b=s.get('touched_by')
            if e and not e['made'] and b and b[0]=='W' and s.get('when')=='up' and s['sure']>=.6 and not merge.near(ev,s['t'],['block'],'W',1.5):ev.append({'t':e['t'],'team':'W','type':'block','who':merge.num(b),'sure':s['sure']})
        elif s.get('foul_on_shot') and s.get('straight') and s.get('last_passer') and s['sure']>=.6:
            trip=[e for e in ev if e['type']=='ft' and e['team']=='W' and -3<=e['t']-s['t']<=45 and e['who']==merge.num(s['shooter'])];m=next((e for e in trip if e['made']),None)
            if m:m['assist']=merge.num(s['last_passer'])
    twice(ev,was);return tidy(ev,was,second+third)
if __name__=='__main__':
    if len(sys.argv)<4:
        import tempfile;d=Path(tempfile.mkdtemp());S=lambda t,m,**k:{'t':t,'team':'M','type':'shot','who':21,'made':m,'value':2,'sure':.9,**k}
        (d/'a').write_text(json.dumps({'t':10,'team':'W','type':'turnover','who':42})+'\n');(d/'b').write_text('\n'.join(map(json.dumps,[{'t':10.5,'team':'W','type':'turnover','who':42},S(20,False),{'t':21,'team':'W','type':'rebound','who':5,'kind':'def'},S(30,False),{'t':31,'team':'W','type':'rebound','who':5,'kind':'def'},{'t':40,'team':'W','type':'ft','who':15,'made':False},{'t':50,'team':'W','type':'ft','who':15,'made':True}])))
        o=finish([d/'a',d/'b'],[{'t':20,'kind':'shot','shooter':'M21','made':True,'value':2,'sure':.8}],[{'t':30,'kind':'close','touched_by':'W42','when':'up','made':False,'sure':.8},{'t':40,'kind':'line','shooter':'W15','foul_on_shot':True,'straight':True,'last_passer':'W8','sure':.9}])
        c=lambda k:[e for e in o if e['type']==k]
        assert len(c('turnover'))==1 and [r['t'] for r in c('rebound')]==[31] and c('block')[0]['who']==42 and c('ft')[1]['assist']==8 and 'assist' not in c('ft')[0];
        z=[S(20,True),S(22,True)];twice(z,{(20,'M'):False,(22,'M'):True});assert [e['made'] for e in z]==[False,True];print('ok')
    else:Path(sys.argv[3]).write_text('\n'.join(map(json.dumps,finish(sys.argv[4:],merge.R(sys.argv[1].split(',')),merge.R(sys.argv[2].split(',')) if sys.argv[2] else [])))+'\n')
