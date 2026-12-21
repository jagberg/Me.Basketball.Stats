"""Check saved development evidence and the locally pinned files."""
from pathlib import Path
from collections import Counter
from math import dist
import json,hashlib
P=Path(__file__).resolve().parent
def read(name):return json.loads((P/name).read_bytes())
assert __debug__
for k,sha in zip(('rtm','yolox','damo','rf','jersey','digits'),('b41dec192eeb','ad60ffd84c81','1ca20f40035a','46c33088c790','1846942943fe','e206dc941970'),strict=True):
    meta=read(k+'/meta.json')
    assert meta['sha'].startswith(sha)
    for f in meta['siblings']:
        if 'lfs'in f and f['rfilename'].endswith(('.pt','.onnx','.safetensors')):
            assert hashlib.file_digest((P/k/f['rfilename']).open('rb'),'sha256').hexdigest()==f['lfs']['sha256']
stats=read('scores.json')
for k,h,w in [('rtm',160,3),('yolox',65,0),('damo',172,3),('rf',246,63)]:
    assert read(k+'.json')['stats']['calls']==1444
    v=stats['ball'][k+'0.3']
    assert (v['hit'],v.get('wrong',0),v['missing'])==(h,w,400-h-w)
for result in stats['events'].values():
    assert result['match']['match']==34 and result['changed']==0 and result['reach'].get('L',0)==0
rows=read('ensemble.json')
assert len(rows)==227 and all(r['selected']==r[k] for r in rows for k in ('pair','confirm','pair_guard','confirm_guard'))
points=read('points.json')
for key in ('pair','selected','pair_guard'):
    c=Counter('absent' if str(f)not in points[k][key]else 'hit' if dist(xy,points[k][key][str(f)])<=12 else 'wrong'for k,f,xy in read('marks.json'))
    assert (c['hit'],c['wrong'])==((351,3) if key=='pair'else (348,2))
marks=(P.parents[1]/'read-42/marks.txt').read_text().strip()
for g,n in zip('01ND',(288,288,158,144),strict=True):
    rows=read(f'jerseys{g}.json')
    assert len(rows)==n and all(len(r['reads'])==6 for r in rows.values())
    assert not any(int(x[0])==(42 if g in '01'else 35)for r in rows.values() for mode in r['reads'].values()for x in mode)
    if g in '01':
        assert sum(marks[int(i)]=='W'for i in rows)==(42 if g=='0'else 20)
        assert sum(marks[int(i)]=='W' and bool(r['box'] and r['box'][0]>=.30)for i,r in rows.items())==(28 if g=='0'else 8)
print('Verified all six weight sets, 5,776 detector calls, 878 jersey crops, 400 marks and 227 catch decisions.')
