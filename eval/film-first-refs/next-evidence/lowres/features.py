"""Independent reader input, one row per frozen detection, five views per row."""
import sys,time
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path[:0]=[str(P),str(P.parents[1]/'digit-pairs'),str(P.parent/'number-transfer')]
from recognize import restore,probabilities,decode,np
import runpy
sensor=runpy.run_path(str(P/"extract.py"))
games,digest,STORE=[sensor[k] for k in ("games","digest","STORE")]
sys.path.insert(0,str(P.parent/"number-transfer"))
from train import digits

def build(key,net):
    start=time.monotonic()
    raw=P/f'{key}.npz'
    dest=P/f'features-{key}.npz'
    if dest.exists():
        with np.load(dest) as d:assert d['sha'].item()==digest(raw)
        return
    with np.load(raw) as d:
        tiles,good,rows=d['tiles'],d['good'],d['fields']
    n=len(rows)
    assert good[:,0].all() and tiles.shape==(n,5,56,56,3)
    if key in ('s','q'):
        i='sq'.index(key)
        from pins import TILES
        path=STORE/f'{i}.npz'
        assert digest(path)==TILES[i]
        with np.load(path) as data:
            original=data['tiles']
            assert np.array_equal(data['fields'],rows)
        # Initial extraction rounded height via multiply/divide. Pin native centres exactly.
        delta=np.abs(original.astype('i2')-tiles[:,0])
        print('native differences',key,int(delta.max()),int((delta>0).sum()),flush=True)
        assert delta.max()<=2 and (delta>0).mean()<.000001
        tiles[:,0]=original
        del delta,original
    x,g=decode(tiles.reshape(-1,56,56,3))
    prob=probabilities(net,x).reshape(n,5,21)
    x=x.reshape(n,5,20,20)
    kit=g.reshape(n,5,4)[:,:,-1].astype(bool)
    if key in ('s','q'):
        i='sq'.index(key)
        with np.load(STORE/f'{i}.npz') as data:
            assert np.array_equal(tiles[:,0],data['tiles'])
        baseline,gate=digits(i)
        print('replay',key,np.max(np.abs(baseline-prob[:,0])),(gate!=kit[:,0]).sum(),flush=True)
        assert np.allclose(baseline,prob[:,0],atol=2e-5) and np.array_equal(gate,kit[:,0])
    with dest.with_suffix('.part').open('wb') as out:
        np.savez(out,x=x,kit=kit,good=good,fields=rows,digits=prob,sha=digest(raw))
    dest.with_suffix('.part').rename(dest)
    print(key,n,kit[:,0].sum(),(kit&good).sum(),round(time.monotonic()-start,2),digest(dest),flush=True)

if __name__=='__main__':
    assert __debug__
    net=restore()
    for key in sys.argv[1:]:
        assert key in games
        for _ in range(500):
            if (P/f'{key}.npz').exists():break
            time.sleep(3)
        build(key,net)
