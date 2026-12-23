import json,sys
K=json.load(open('out/turn2-3-key.json'));A={int(k):v for k,v in json.load(open(sys.argv[1])).items()}
KD=('tov','stl','blk')
for r in sorted(K,key=lambda r:('real'not in r,-max(A[r['n']][k]for k in KD))):
    a=A[r['n']];print(r['n'],r['game'],f"{int(r['t']//60)}:{r['t']%60:05.2f}",'REAL '+r['real'][0][1]if'real'in r else'other','first',r['first'],{k:a[k]for k in KD},a['why'][:140])
for c in(40,50,60,70,80):print(c,'found',sum(any(a>=c for a in[A[r['n']][r['real'][0][1]]])for r in K if'real'in r),'others',sum(max(A[r['n']][k]for k in KD)>=c for r in K if'real'not in r))
