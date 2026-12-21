from pathlib import Path
import sys,json
from collections import Counter
P=Path(__file__).resolve().parent
def grade(g):
    data=json.loads((P/f'jerseys{g}.json').read_text())
    print(g,len(data),'boxes',sum(bool(row['box']and row['box'][0]>=.3)for row in data.values()))
    if g in 'ND':
        print('35 calls',[(head,sum(r['reads'][head][0][0]==35 for r in data.values()))for head in next(iter(data.values()))['reads']])
        return
    marks=(P.parents[1]/'read-42/marks.txt').read_text().strip()
    assert len(marks)==576 and len(data)==288
    print('labels',Counter(marks[int(i)]for i in data))
    for threshold in (.10,.30,.50):
        print('locate',threshold,Counter(marks[int(i)]for i,r in data.items()if r['box'] and r['box'][0]>=threshold))
    for head in next(iter(data.values()))['reads']:
        for j in range(3):
            values={i:r['reads'][head][j]for i,r in data.items()if j<len(r['reads'][head]) and (j!=2 or r['box'][0]>=.30)}
            labels=Counter(marks[int(i)]for i,v in values.items()if v[0]==42)
            print(head,j,len(values),dict(labels),Counter(int(v[0])for v in values.values()).most_common(3))
for g in sys.argv[1:]:grade(g)
