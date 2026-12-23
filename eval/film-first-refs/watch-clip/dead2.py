"""Exp-273 second look: every play at 30 or more plus as many others, renumbered and shuffled. Same pictures. usage: dead2.py OUT ANSWERS..."""
import json,random,shutil,sys
from pathlib import Path
out=Path(sys.argv[1]);out.mkdir();A={}
for a in sys.argv[2:]:A.update({int(k):v for k,v in json.load(open(a)).items()})
K={r['n']:r for r in json.load(open('out/dead-key.json'))};assert set(A)==set(K);hi=[n for n in K if A[n]['dead']>=30];lo=[n for n in K if A[n]['dead']<30];random.Random(2732).shuffle(lo);P=hi+lo[:max(len(hi),4)];random.Random(2733).shuffle(P);src=out.parent/'dead'
for i,n in enumerate(P,1):
    u='35'if K[n]['game']in'ND'else'42'
    for p in'ab':shutil.copyfile(src/f'{n:02}-{u}-{p}.jpg',out/f'{i:02}-{u}-{p}.jpg')
json.dump({i:n for i,n in enumerate(P,1)},open('out/dead2-map.json','w'));print(len(P),'plays,',len(hi),'flagged')
