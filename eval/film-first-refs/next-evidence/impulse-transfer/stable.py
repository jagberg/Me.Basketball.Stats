"""Keep film evaluation at window level. Merge repeated observations separately."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from challenge import a,parse
small=['east','west','up','down','ahead','delay']
drops=['skip'+str(i)for i in range(5)]

def group(rows,method):
    groups=[]
    for idx,r in enumerate(rows):
        p=parse(r[method])
        if not p:continue
        for group in groups:
            if all(r['g']==rows[j]['g']and r['window']['rim_x']==rows[j]['window']['rim_x']and
                   a.agree(p,parse(rows[j][method])) for j in group):
                group.append(idx)
                break
        else:groups.append([idx])
    assert sorted(i for g in groups for i in g)==[i for i,r in enumerate(rows)if r[method]]
    return groups

def run():
    rows=[]
    for r,v in zip(a.read(P/'challenge.json'),a.read(P/'vanish.json'),strict=True):
        assert r['g']==v['g'] and r['window']==v['window'] and r['real']==v['prior']
        out={k:r[k]for k in ('g','window','previous')}
        paths={k:parse(r[k]or v[k]) for k in ['real']+small+drops}
        p=paths['real']
        out['full']=p
        for key,tests in [('small',small),('drops',drops),('joint',small+drops)]:
            n=sum(a.agree(p,paths[t])for t in tests)
            out[key]=p if n*2>len(tests) else out['previous']
            out[key+'_all']=p if n==len(tests) else out['previous']
        rows.append(out)
    index={k:group(rows,k)for k in rows[0]if k not in ('g','window')}
    print({k:len(v)for k,v in index.items()})
    (P/'unique.json').write_text(json.dumps(index))
    (P/'stable.json').write_text(json.dumps(rows,separators=(',',':')))

if __name__=='__main__':
    def trial(t,x):
        return dict(g='D',window=dict(rim_x=100),p=dict(frame=t,body={f:[x,0] for f in range(t,t+10)}))
    assert group([trial(2,0),trial(3,8),trial(4,16),trial(10,0)],'p')==[[0,1],[2],[3]]
    run()
