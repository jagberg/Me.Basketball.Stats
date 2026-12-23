"""Exp-267. usage: shot2_score.py ANSWERS.json"""
import json,sys
A={int(k):v for k,v in json.load(open(sys.argv[1])).items()};K=json.load(open('out/shot2-3-key.json'));sys.argv=['x','w263']
import fuse262 as f
t=f.t;m=lambda x:f"{int(x//60)}:{x%60:05.2f}";real=lambda r:t.near(r['t'],t.truth(r['game'],t.SHOT),t.SHOT)
for r in sorted(K,key=lambda r:(r['type'],not real(r),-A[r['n']]['shot'])):a=A[r['n']];print(r['type'],r['game'],m(r['t']),'REAL'if real(r)else'-','shot',a['shot'],'live',a['live'],a['kind'],a['why'][:150])
sp=[r for r in K if r['type']=='split'];pick={g:[f.best([x for x in t.G if x!=g],w)for w in('shot','reb')]for g in t.G}
for live in(0,50):
    ok=lambda r:A[r['n']]['shot']>=60 and A[r['n']]['live']>=live
    print('live cut',live,'real kept',sum(ok(r)for r in sp if real(r)),'of',sum(bool(real(r))for r in sp),'others kept',sum(ok(r)for r in sp if not real(r)),'controls',sum(ok(r)for r in K if r['type']=='control'))
    def full(g):
        S=[r for r in sp if r['game']==g];near=lambda x:any(abs(x-r['t'])<=1.5 for r in S);B=f.take(g,'reb',pick[g][1]);P=[c for c in f.take(g,'shot',pick[g][0])if not near(c['t'])]
        for r in S:
            if ok(r):
                c=dict(min(f.C[g,'shot'],key=lambda c:abs(c['t']-r['t'])));a=A[r['n']];k=str(a['kind'])
                if c['kind']is None:c['kind']='ft'if k=='ft'else'fga'
                if c['kind']=='fga'and not c.get('value'):c['value']=int(k)if k in'23'and k else None
                P.append(c)
        S2=[p for p in f.fo.foul(P+[b for b in B if b['kind']=='oreb'])if p['kind']in t.SHOT];return[p for p in f.ph.pool((1,2,3,4),g,1)if p['kind']not in t.SHOT+t.REB]+S2+B
    t.score('exp-262'if not live else'',lambda g:f.full(g,*pick[g]))if not live else None;t.score(f'closer look on split shots, live {live}'+(''if not live else' (not the rule)'),full)
