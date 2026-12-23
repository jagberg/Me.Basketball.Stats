"""Exp-269. usage: dest_score.py ANSWERS.json"""
import json,sys
B={int(k):v for k,v in json.load(open(sys.argv[1])).items()};K=json.load(open('out/dest-key.json'));A={int(k):v for k,v in json.load(open('out/shot2-answers/1.json')).items()};sys.argv=['x','w263']
import fuse262 as f
t=f.t;m=lambda x:f"{int(x//60)}:{x%60:05.2f}";real=lambda r:t.near(r['t'],t.truth(r['game'],t.SHOT),t.SHOT)
for r in sorted(K,key=lambda r:(not real(r),-B[r['n']]['basket'])):b=B[r['n']];e=real(r);print(r['type'],r['game'],m(r['t']),f"REAL made={e['made']}"if e else'-','basket',b['basket'],b['to'],'made',b['made'],b['why'][:140])
keep={(r['game'],round(r['t'],2))for r in K if B[r['n']]['basket']>40};print('real kept',sum((r['game'],round(r['t'],2))in keep for r in K if real(r)),'of',sum(bool(real(r))for r in K))
S0=[r for r in json.load(open('out/shot2-3-key.json'))if r['type']=='split'];pick={g:[f.best([x for x in t.G if x!=g],w)for w in('shot','reb')]for g in t.G}
def full(g,use=True):
    S=[r for r in S0 if r['game']==g];near=lambda x:any(abs(x-r['t'])<=1.5 for r in S);R=f.take(g,'reb',pick[g][1]);P=[c for c in f.take(g,'shot',pick[g][0])if not near(c['t'])and not(use and any(r['game']==g and abs(r['t']-c['t'])<=1.5 and B[r['n']]['basket']<=40 for r in K))]
    for r in S:
        a=A[r['n']]
        if a['shot']>=60 and(not use or(g,round(r['t'],2))in keep):
            c=dict(min(f.C[g,'shot'],key=lambda c:abs(c['t']-r['t'])));k=str(a['kind'])
            if c['kind']is None:c['kind']='ft'if k=='ft'else'fga'
            if c['kind']=='fga'and not c.get('value'):c['value']=int(k)if k in('2','3')else None
            P.append(c)
    S2=[p for p in f.fo.foul(P+[b for b in R if b['kind']=='oreb'])if p['kind']in t.SHOT];return[p for p in f.ph.pool((1,2,3,4),g,1)if p['kind']not in t.SHOT+t.REB]+S2+R
if __name__=='__main__':
    t.score('exp-262',lambda g:f.full(g,*pick[g]));t.score('exp-267 rule',lambda g:full(g,False));t.score('exp-269 rule',full)
    for g in t.G:
        P=[p for p in full(g)if p['kind']in t.SHOT];T=t.truth(g,t.SHOT);print(g,'missed',[(e['kind'],m(e['t']))for e in T if not t.near(e['t'],P,t.SHOT)],'extra',[(p['kind'],m(p['t']))for p in P if not t.near(p['t'],T,t.SHOT)],'wrong',[(m(e['t']),(e['kind'],e['value'],e['made']),(q['kind'],q.get('value'),q['made']))for e in T if(q:=t.near(e['t'],P,t.SHOT))and(q['kind'],q['made'],q.get('value')if q['kind']=='fga'else None)!=(e['kind'],e['made'],e.get('value')if e['kind']=='fga'else None)])
