"""Research-only runner. One input, locally trained models and a fresh output directory."""
import sys,os,time,runpy,json
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from expand import extend_set
from body import route,sensor,np,seed
from adapt import prob,torch,pool
from letters import model,probabilities,decode
sys.path.insert(0,str(P.parents[1]/'route-720'))
import direction

def forest(trees,x):
    ids=np.arange(len(x))
    total=np.zeros(len(x))
    for t in trees:
        node=np.zeros(len(x),int)
        for _ in range(len(t)):
            active=ids[t[node,0]>=0]
            if not len(active):break
            current=t[node[active]]
            right=x[active,current[:,2].astype(int)]>current[:,3]
            node[active]=current[np.arange(len(active)),right.astype(int)].astype(int)
        assert np.all(t[node,0]==-1)
        total+=t[node,4]
    return total/len(trees)

def load(i):
    nets=[]
    with np.load(P/f'weights-{i}.npz') as weights:
        for j in range(4):
            net=model()
            net.load_state_dict({k:torch.from_numpy(weights[f'{j}-{k}']) for k in net.state_dict()})
            nets.append(net.eval())
        trees=[weights[f'tree{j}'] for j in range(180)]
        return nets,trees,int(weights['pool']),float(weights['cut'])

def classify(bundle,d):
    nets,trees,view,cut=bundle
    mask=d['kit']&d['good']
    if not view:mask[:,1:]=False
    x=d['x']
    readings=[]
    if not mask.any():return np.zeros(len(x)),np.zeros(len(x),bool)
    with torch.inference_mode():
        bits=probabilities(nets[0],x[:,0])
        certain=(forest(trees,bits)>=.80)&mask[:,0]
        batch=torch.from_numpy(x[mask][:,None])
        for net in nets[1:]:
            raw=np.zeros(mask.shape,'f')
            raw[mask]=torch.cat([prob(net(a)) for a in torch.split(batch,512)]).numpy()
            readings.append(pool(raw,d)[:,view])
    p=np.median(readings,axis=0)
    return p*(p>=cut),certain

def anchors(b,objects,film,crops,bundles):
    start=time.monotonic()
    rows=objects[objects[:,1]==3].copy()
    rows[:,0]=np.rint(rows[:,0]*25)
    rows[:,3:7]*=2
    if len(rows)==0:return np.empty(0,int),0
    tiles,good=sensor['views'](film,rows,'number',threads=10)
    x,kit=decode(tiles.reshape(-1,56,56,3))
    del tiles
    d=dict(x=x.reshape(len(rows),5,20,20),kit=kit[:,-1].reshape(len(rows),5).astype(bool),good=good)
    z=route.reid.features(crops)
    votes=[]
    for bundle in bundles:
        p,strict=classify(bundle,d)
        votes.append(extend_set(p,strict,False,b,z,rows,crops))
    pos=seed(b,rows,np.minimum.reduce(votes))
    print('Measured full number stage',len(rows),len(pos),time.monotonic()-start,flush=True)
    return pos,len(rows)

def isolate():
    # Legacy research modules use top-level names also used by the benchmark.
    for name,m in list(sys.modules.items()):
        src=getattr(m,'__file__',None)
        if src and P.parents[1] in Path(src).parents and Path(src).parent != P.parents[1]/'route-720':
            sys.modules.pop(name,None)
    sys.path[:]=[path for path in sys.path if P.parents[1] not in Path(path).parents]

def launch():
    assert __debug__
    start=time.monotonic()
    sys.path.insert(0,str(P.parents[1]/'research-entry'))
    import research
    research.PROFILES={(1920,1080):('Ruzzty #42','ruzzty','route-720/benchmark720.py')}
    plan=research.plan(sys.argv[1])
    indices={'0':[0],'1':[1],'both':[0,1]}[sys.argv[2]]
    bundles=[load(i) for i in indices]
    print('Fresh',plan.directory,indices,flush=True)
    def sweep(b,objects,film):
        with np.load(plan.directory/'proxy.npz') as z:
            assert np.array_equal(z['people'],b) and np.array_equal(z['objects'],objects)
            return anchors(b,objects,film,z['crops'],bundles)
    route.seeds=sweep
    os.environ['ROUTE720_FORCE_NUMBERS']='1'
    route.install(plan.film)
    direction.install()
    if sys.argv[3:] in (["--paired"],["--recover"],["--consensus"]):
        sys.path.insert(0,str(P))
        if sys.argv[3:]==["--consensus"]:
            import rim_vote
            rim_vote.install()
        import repeat_ft
        repeat_ft.install(direction.fusion)
        if sys.argv[3:] in (["--recover"],["--consensus"]):
            import pair_recovery
            pair_recovery.install(direction.fusion)
    elif sys.argv[3:]:raise ValueError("Unknown option")
    # Suppress fallback to a different identity method on insufficient evidence.
    def guarded(path):
        route.run(path)
        if route.STATE['model'] is None:raise RuntimeError('Insufficient number evidence')
    route.identity.run=guarded
    sys.argv=[str(plan.worker),str(plan.film),str(plan.directory)]
    isolate()
    runpy.run_path(str(P.parents[1]/'timing-views/benchmark.py'),run_name='__main__')
    print('Full wrapper seconds excluding imports',time.monotonic()-start,flush=True)

if __name__=='__main__':launch()
