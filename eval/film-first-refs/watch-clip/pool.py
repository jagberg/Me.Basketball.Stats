"""Exp-256 look-ahead. What would pooling two film versions give, using saved answers only? usage: pool.py
Boards: a rebound counts if either version's app credits it, or the mean of the two judges' scores (nearest sheet within 1.5 s, 0 if none) passes a cut."""
import subprocess,sys,json
code='''
import sys,json;sys.argv=['x','%d']
import ten as t,json
print(json.dumps({g:dict(app=[p for p in t.app(g)if p['kind'] in t.REB],judge=[dict(t=r['t'],reb=r['reb'],side=r['side'])for r in t.j.reb if r['game']==g],truth=t.truth(g,t.REB))for g in t.G}))'''
R={k:json.loads(subprocess.run([sys.executable,'-B','-c',code%k],capture_output=True,text=True,check=True).stdout.splitlines()[-1])for k in(3,4)}
def grade(T,P):
    free=list(P);n=0
    for t in sorted(T,key=lambda x:x['t']):
        c=[p for p in free if abs(p['t']-t['t'])<=1.5]
        if c:q=min(c,key=lambda p:abs(p['t']-t['t']));free.remove(q);n+=q['kind']==t['kind']
    return n,len(free)
for how in('3','4','mean','max','both>='):
    for cut in(50,60,70,80):
        tot=[0,0];bad=[]
        for g in'NDSQ':
            P=[]
            for k in(3,4)if how not in'34'else(int(how),):
                for p in R[k][g]['app']:
                    if all(abs(p['t']-q['t'])>1.5 for q in P):P.append(p)
            J=sorted([dict(r,k=k)for k in(3,4)for r in R[k][g]['judge']],key=lambda r:-r['reb']);used=[]
            for r in J:
                if how in'34'and r['k']!=int(how)or any(abs(r['t']-u)<=1.5 for u in used):continue
                used.append(r['t']);v={k:max((q['reb']for q in R[k][g]['judge']if abs(q['t']-r['t'])<=1.5),default=0)for k in(3,4)}
                s={'mean':(v[3]+v[4])/2,'max':max(v.values()),'both>=':min(v.values())}.get(how,r['reb'])
                if s>=cut and r['side']in('off','def')and all(abs(r['t']-q['t'])>1.5 for q in P):P.append(dict(t=r['t'],kind='oreb'if r['side']=='off'else'dreb'))
            n,x=grade(R[3][g]['truth'],P);tot[0]+=n;tot[1]+=x
        print(how,cut,f'{tot[0]}/17 right side, extras {tot[1]}')
