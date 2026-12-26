"""Leftover ideas on the five scored games, tuned on the others and checked on the one held out: leftover.py
A drop plays under a confidence, per stat. B multiply each stat by the sheet-to-film ratio of the other two games. C stricter assists by time held and dribbles (second look). D offensive rebounds only when a second look saw them.
E a steal for every opponent turnover in live play. F the average of the first read and the last version. G turnovers from balancing both teams' possessions. H the best any mix of the versions could do, picked by looking at the sheet (a ceiling, not a method). I every version on every game, and each stat's misses. J team points read straight off the scoreboard. K the middle value of all versions. L version 6 with offensive rebounds counted only when seen twice. M what that does to the turnover balance."""
import json,sys
from pathlib import Path
import score
from gaps import R
P=Path.home()/'Movies/GloryLeague/Development/ruzzty';G=['2026-12-03','2026-10-22','2026-09-17','2026-11-26','2026-10-15'];C=score.C
ev={g:R([P/'reads'/g/'v4.jsonl']) for g in G};S={g:json.loads((P/'sheets'/f'{g}.json').read_text())['team'] for g in G}
look={g:R(sorted((P/'reads'/g/'second').glob('*.jsonl'))) for g in G}
tot=lambda e:[score.box(e)['team'][c] for c in C]
near=lambda t,s:sum(score.close(a,b) for a,b in zip(t,s))
base={g:near(tot(ev[g]),S[g]) for g in G};print('version 4',base)
for g in G:print('  ',g,' '.join(f'{c} {a}/{b}' for c,a,b in zip(C,tot(ev[g]),S[g]) if not score.close(a,b)))
K={'OREB':lambda e:e['type']=='rebound' and e.get('kind')=='off','DREB':lambda e:e['type']=='rebound' and e.get('kind')!='off','STL':lambda e:e['type']=='steal','BLK':lambda e:e['type']=='block','TOV':lambda e:e['type']=='turnover'}
def cut(e,c,x):return [p for p in e if not(K[c](p) and p.get('sure',1)<x)] if c!='AST' else [{**p,'assist':None} if p.get('assist') is not None and p.get('sure',1)<x else p for p in e]
err=lambda e,g,c:abs(tot(e)[C.index(c)]-S[g][C.index(c)])/max(1,S[g][C.index(c)])
print('A least confidence per stat')
for h in G:
    e=ev[h];pick={}
    for c in [*K,'AST']:
        best=min([0,.5,.6,.7,.8,.9],key=lambda x:(sum(err(cut(ev[g],c,x),g,c) for g in G if g!=h),x));pick[c]=best;e=cut(e,c,best)
    print('  held out',h,near(tot(e),S[h]),'v',base[h],pick)
print('B ratio from the other two')
for h in G:
    o=[g for g in G if g!=h];t=tot(ev[h]);a=[sum(S[g][i] for g in o)/max(1,sum(tot(ev[g])[i] for g in o)) for i in range(13)];print('  held out',h,near([round(x*y) for x,y in zip(t,a)],S[h]),'v',base[h],{c:round(y,2) for c,y in zip(C,a)})
print('C assists: longest hold and most dribbles allowed')
def strict(g,hold,drib):
    out=[]
    for p in ev[g]:
        if p.get('assist') is not None and p['type']=='shot':
            s=next((s for s in look[g] if s['kind']=='shot' and abs(s['t']-p['t'])<=2.5),None)
            if s and ((s.get('seconds_held') or 0)>hold or (s.get('dribbles') or 0)>drib):p={**p,'assist':None}
        out.append(p)
    return out
i=C.index('AST')
for h in G:
    b=min([(a,d) for a in(1,1.5,2,3,99) for d in(0,1,2,3,99)],key=lambda k:(sum(err(strict(g,*k),g,'AST') for g in G if g!=h),-k[0],-k[1]));print('  held out',h,'assists',tot(strict(h,*b))[i],'was',tot(ev[h])[i],'sheet',S[h][i],'rule',b)
print('D offensive rebounds seen twice')
for h in G:
    e=[p for p in ev[h] if not(K['OREB'](p) and p['team']=='W') or any(abs(s['t']-p['t'])<=2.5 and s.get('rebound_kind')=='off' for s in look[h])];j=C.index('OREB');print('  ',h,tot(e)[j],'was',tot(ev[h])[j],'sheet',S[h][j])
print('E steal for every live opponent turnover')
DEAD=('out of bounds','violation','travel','offensive foul','double dribble','other','team','three seconds','shot clock')
for g in G:
    n=sum(p['type']=='turnover' and p['team']=='M' and not any(k in str(p.get('kind')).lower() for k in DEAD) for p in ev[g]);j=C.index('STL');print('  ',g,n,'was',tot(ev[g])[j],'sheet',S[g][j])
first={g:R(sorted((P/'reads'/g/('named' if (P/'reads'/g/'named').exists() else 'read1')).glob('*.jsonl'))) for g in G}
print('F average of first read and version 4')
for g in G:
    t=[round((a+b)/2+1e-9) for a,b in zip(tot(first[g]),tot(ev[g]))];print('  ',g,near(t,S[g]),'v',base[g],'first read alone',near(tot(first[g]),S[g]))
print('G turnovers so that both teams have the same number of possessions')
def poss(e,w,tov=True):b=score.box(e,w)['team'];return b['FGA']-b['OREB']+.44*b['FTA']+(b['TOV'] if tov else 0)
for g in G:j=C.index('TOV');print('  ',g,round(poss(ev[g],'M')-poss(ev[g],'W',False)),'was',tot(ev[g])[j],'sheet',S[g][j])
print('H ceiling: best version per stat, chosen with the sheet open')
for g in G:
    V=[tot(first[g])]+[tot(R([P/'reads'/g/f'{v}.jsonl'])) for v in('v3','v3b','v4','v5','v6') if (P/'reads'/g/f'{v}.jsonl').exists()]
    print('  ',g,sum(any(score.close(v[i],S[g][i]) for v in V) for i in range(13)),'v',base[g],'never close:',[f'{c} {[v[i] for v in V]}/{S[g][i]}' for i,c in enumerate(C) if not any(score.close(v[i],S[g][i]) for v in V)])
print('I every version on every game: close of 13, and exact')
def versions(g):return {'first':tot(first[g]),**{v:tot(R([P/'reads'/g/f'{v}.jsonl'])) for v in('v3b','v4','v5','v6') if (P/'reads'/g/f'{v}.jsonl').exists()}}
VS={g:versions(g) for g in G}
for g in G:print('  ',g,{v:(near(t,S[g]),sum(a==b for a,b in zip(t,S[g]))) for v,t in VS[g].items()})
for v in('first','v4','v6'):print('  ',v,'stat: games close of 5 (film minus sheet per game)',' | '.join(f"{c} {sum(score.close(VS[g][v][i],S[g][i]) for g in G)} ({' '.join(f'{VS[g][v][i]-S[g][i]:+d}' for g in G)})" for i,c in enumerate(C)))
print('J points off the scoreboard')
from boards import sides
for g in G:
    if not (P/'reads'/g/'board').exists():continue
    bd=R([P/'reads'/g/'board'/'board.jsonl']);m=dict(sides(ev[g],bd));q=[b for b in bd if b.get(m['W']) is not None and b.get(m['M']) is not None][-1];print('  ',g,'board',q[m['W']],q[m['M']],'sheet',S[g][0],json.loads((P/'sheets'/f'{g}.json').read_text())['stretches']['theirs'][-1])
print('K middle value of all versions')
from statistics import median
for g in G:t=[round(median(v[i] for v in VS[g].values())+1e-9) for i in range(13)];print('  ',g,near(t,S[g]),'v6',near(VS[g]['v6'],S[g]))
print('L version 6 again with offensive rebounds seen twice; no tuned number')
from six import six
def twice(e,g):return [p for p in e if not(K['OREB'](p) and p['team']=='W') or any(abs(s['t']-p['t'])<=2.5 and s.get('rebound_kind')=='off' for s in look[g])]
def both(e,g):return [p for p in e if not K['OREB'](p) or any(abs(s['t']-p['t'])<=2.5 and s.get('rebound_kind')=='off' for s in look[g])]
for n,f in(('W only',twice),('both teams',both)):
    for g in G:
        src=P/'reads'/g/'v5.jsonl';src=src if src.exists() else P/'reads'/g/'v4.jsonl'
        t=tot(six(f(R([src]),g),look[g])[0]);print('  ',n,g,near(t,S[g]),'v6',near(VS[g]['v6'],S[g]),'off:',[f'{c} {a}/{b}' for c,a,b in zip(C,t,S[g]) if not score.close(a,b)])
print('M turnovers listed, balance with every offensive rebound, balance with those seen twice, sheet')
for g in G:
    e=ev[g];f=both(e,g);print('  ',g,tot(e)[12],round(poss(e,'M')-poss(e,'W',False)),round(poss(f,'M')-poss(f,'W',False)),S[g][12],'| M turnovers',score.box(e,'M')['team']['TOV'],'M off reb',score.box(e,'M')['team']['OREB'],'seen twice',score.box(f,'M')['team']['OREB'])
