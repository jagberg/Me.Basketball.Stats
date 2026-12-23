"""Exp-270 to 272. usage: wide_score.py MAKE.json POSS.json..."""
import json,sys
Mk={int(k):v for k,v in json.load(open(sys.argv[1])).items()};P={}
for a in sys.argv[2:]:P.update({int(k):v for k,v in json.load(open(a)).items()})
D={int(k):v for k,v in json.load(open('out/dest-answers/1.json')).items()};sys.argv=['x','w263']
import fuse262 as f
t=f.t;m=lambda x:f"{int(x//60)}:{x%60:05.2f}";KD=('tov','stl','blk');mk=json.load(open('out/wide-make-key.json'));ps=json.load(open('out/wide-poss-key.json'));assert set(Mk)=={r['n']for r in mk}and set(P)=={r['n']for r in ps}
pick={g:[f.best([x for x in t.G if x!=g],w)for w in('shot','reb')]for g in t.G}
def full(g,a,b,c):
    B=f.take(g,'reb',pick[g][1])
    if c:
        R=[r for r in ps if r['game']==g and r['type']=='reb'];B=[p for p in B if not any(abs(p['t']-r['t'])<=.01 for r in R)]+[dict(t=r['t'],kind={'off':'oreb','def':'dreb'}[P[r['n']]['side']])for r in R if P[r['n']]['reb']>=60 and P[r['n']]['side']in('off','def')]
    S=[dict(p)for p in f.fo.foul(f.take(g,'shot',pick[g][0])+[q for q in B if q['kind']=='oreb'])if p['kind']in t.SHOT];O=[p for p in f.ph.pool((1,2,3,4),g,1)if p['kind']not in t.SHOT+t.REB]
    if a:
        for p in S:
            for r in mk:
                if r['game']==g and abs(r['t']-p['t'])<=.01 and Mk[r['n']]['made']is not None:p['made']=Mk[r['n']]['made']
    if b:
        for r in sorted((r for r in ps if r['game']==g and r['type']=='poss'),key=lambda r:-max(P[r['n']][k]for k in KD)):
            k=max(KD,key=lambda k:P[r['n']][k])
            if P[r['n']][k]>=60 and all(q['kind']!=k or abs(q['t']-r['t'])>3 for q in O):O.append(dict(t=r['t'],kind=k))
    return O+S+B
if __name__=='__main__':
    for r in mk:a=Mk[r['n']];e=t.near(r['t'],t.truth(r['game'],t.SHOT),t.SHOT);print('make',r['game'],m(r['t']),'truth',e and e['made'],'wide',a['made'],a['to'],a['why'][:110])
    for r in sorted(ps,key=lambda r:r['type']):
        a=P[r['n']];W=KD if r['type']=='poss'else t.REB;e=t.near(r['t'],t.truth(r['game'],W),W,2.5);print(r['type'],r['game'],m(r['t']),'REAL '+e['kind']if e else'-',{k:a[k]for k in KD+('reb','side','live')},a['before'],'>',a['after'],a['why'][:130])
    for n,x in(('exp-262',(0,0,0)),('270 make or miss',(1,0,0)),('271 possession',(0,1,0)),('272 rebounds',(0,0,1)),('all three',(1,1,1))):t.score(n,lambda g:full(g,*x))
