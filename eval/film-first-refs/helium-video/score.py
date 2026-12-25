import json
O=dict(a=1512,b=1672,c=1850)
P=[dict(p,s=O[p['clip']]+p['t'])for l in open(__file__.replace('score.py','low3.jsonl'))for j in[json.loads(l)]if j.get('event')=='result'for p in json.loads(j['result']['response'])['plays']]
R=[(1523.92,'fga',False),(1525.28,'oreb',None),(1541.32,'ft',True),(1552.76,'ft',False),(1556.32,'fga',False),(1681.04,'dreb',None),(1706.44,'fga',False),(1709.04,'oreb',None),(1710.36,'fga',True),(1862.8,'dreb',None)]
pairs=sorted((abs(p['s']-t),i,k)for i,p in enumerate(P)for k,(t,kind,m)in enumerate(R)if p['kind']==kind and abs(p['s']-t)<=3)
a={};b={}
for d,i,k in pairs:
    if i not in a and k not in b:a[i]=k;b[k]=i
print('found',len(b),'of',len(R),'false',len(P)-len(a))
for k,r in enumerate(R):print(r,'->',(round(P[b[k]]['s'],1),P[b[k]]['made'],P[b[k]]['value'],P[b[k]]['confidence'])if k in b else'MISSED')
for i,p in enumerate(P):
    if i not in a:print('FALSE',round(p['s'],1),p['kind'],p['value'],p['confidence'],p['why'])
