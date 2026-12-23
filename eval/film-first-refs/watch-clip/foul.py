"""Exp-261. usage: foul.py"""
import sys
if __name__=='__main__':sys.argv=['x']
import phase as ph
t=ph.t
def foul(P):
    P=sorted(P,key=lambda p:p['t']);ft=[p['t']for p in P if p['kind']=='ft'];back=[p['t']for p in P if p['kind']=='oreb']
    for t0 in[x for x in ft if not any(0<x-o<25 for o in ft)]:
        w=[p for p in P if p['kind']=='fga'and 8<t0-p['t']<40]
        if w and not any(0<b-w[-1]['t']<6 for b in back):P.remove(w[-1])
    return P
if __name__=='__main__':
    for k in range(5):
        t.K=k;t.score('single',lambda g:ph.R[k][g]);t.score('single + rule',lambda g:foul(ph.R[k][g]))
    t.K='p';u=lambda g:ph.pool((1,2,3,4),g,1);t.score('pool 1-4',u);t.score('pool 1-4 + rule',lambda g:foul(u(g)))
    for g in t.G:print(g,'dropped',[round(p['t'],1)for p in u(g)if p['t']not in{q['t']for q in foul(u(g))}],'on original',[round(p['t'],1)for p in ph.R[0][g]if p['t']not in{q['t']for q in foul(ph.R[0][g])}])
