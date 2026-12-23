"""Exp-251. Join the build's shots with the judge's, with a veto and a better fouled-shot rule. Judge answers and build output in; labels only grade.
usage: join251.py K [plain]      K = 2, 3 or 4; plain prints what each part does on its own
Rules: 1 add judge shots scored 95+; 2 drop a build shot whose own sheet scored under 20; 3 the judge says which are free throws where it has a sheet;
4 the last shot 8 to 40 s before a first free throw was the fouled attempt and is dropped, whoever credited it, unless our player rebounded in between."""
import json,re,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path[:0]=[str(H)]
import probe as p
F=p.F;runs=F.runs;K=int(sys.argv[1]);runs.ALLOWED=(K,);cred=runs.runs();O=H/'out';f=lambda t:f'{int(t//60)}:{t%60:05.2f}'
def answers(d):
    A={}
    for q in Path(d).glob('*.json'):A.update({int(a):b for a,b in json.loads(q.read_text()).items()})
    return A
def load(key,d,k=None):
    A=answers(O/d);return [dict(r,**A[r['n']])for r in json.loads((O/key).read_text())if k is None or r['k']==k]
if K==4:   # exp-252 judged every moment in one set; split it the way exp-251 had it
    J4=load('full4-shots-key.json','full4-shots-answers');near=lambda r:any(abs(r['t']-c['t'])<=1.5 for c in cred[r['game'],K]if c['kind']in('fga','ft'));own=[r for r in J4 if near(r)];new=[r for r in J4 if not near(r)]
else:new=load('cloud2-key.json','cloud2-answers')if K==2 else load('clean3-shots-key.json','clean3-shots-answers');own=load('veto-key.json','veto-answers',K)
reb=load('clean3-boards-key.json','clean3-boards-answers')if K==3 else load('full4-boards-key.json','full4-boards-answers')if K==4 else []   # k = 2 rebounds were never judged
def join(g,veto=1,label=1,foul=2,cut=95):
    J=[r for r in new if r['game']==g];M=[]
    for c in cred[g,K]:
        if c['kind']not in('fga','ft'):continue
        s=[r for r in own if r['game']==g and abs(r['t']-c['t'])<=1.5];b=min(s,key=lambda r:abs(r['t']-c['t']),default=None)
        if veto and s and max(r['shot']for r in s)<20:continue
        M.append((c['t'],bool(b['ft'])if label and b and b['shot']>=50 else c['kind']=='ft','build'))
    keep=[]
    for r in sorted(J,key=lambda r:-r['shot']):
        if r['shot']>=cut and all(abs(r['t']-q[0])>F.TOL for q in M+keep):keep.append((r['t'],bool(r.get('ft')),'judge'))
    M=sorted(M+keep);ft=[t for t,x,_ in M if x]
    back=[r['t']for r in reb if r['game']==g and r['reb']>=80 and r['side']=='off']+[c['t']for c in cred[g,K]if c['kind']=='oreb']
    for t0 in[t for t in ft if not any(0<t-o<25 for o in ft)]if foul else[]:
        w=[m for m in M if not m[1]and 8<t0-m[0]<40 and(foul==2 or m[2]=='judge')]
        if w and not(foul==2 and any(0<b-w[-1][0]<6 for b in back)):M.remove(w[-1])
    return M
def show(name,**a):
    tot=[0,0,0];out=[];miss={};extra={}
    for g in'NDQS':
        M=join(g,**a);T=p.truth(g);n,x,m=F.grade(T,[q[0]for q in M]);tot=[tot[0]+n,tot[1]+len(T),tot[2]+x];out.append(f'{g} {n}/{len(T)}+{x}');miss[g]=[f(v)for v in m];extra[g]=[(f(q[0]),q[2])for q in M if min(abs(q[0]-v)for v in T)>F.TOL]
    print(f'k={K} {name:30}',' | '.join(out),f'| ALL {tot[0]}/{tot[1]} extras {tot[2]}');return miss,extra
if __name__=='__main__':
    show('build and judge, no rules',veto=0,label=0,foul=0);show('+ old fouled-shot rule',veto=0,label=0,foul=1);show('+ veto',label=0,foul=1);show('+ judge names free throws',foul=1)
    for c in(80,50):show(f'all, cut-off {c}',cut=c)
    m,x=show('all, cut-off 95');print('missed',m,'\nextras',x)
