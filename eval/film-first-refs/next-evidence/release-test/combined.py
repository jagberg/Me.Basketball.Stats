"""Repeat adaptive extraction from the previous saved incumbent, then challenge it."""
from pathlib import Path
import time,sys,json,tempfile,subprocess
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from escape import a,I
from restore import reread,open_model,cv2
import reread as poses

if __name__=='__main__':
    assert sys.argv[1:]==['--adaptive']
    cv2.setNumThreads(1)
    tic=time.monotonic()
    # Isolate all outputs from the previous round. The reference is only read by the final comparison.
    poses.P=P
    (P/'adaptive.json').write_bytes((I/'adaptive.json').read_bytes())
    with tempfile.TemporaryDirectory() as work:
        exe=Path(work)/'joints'
        subprocess.run(['swiftc',a.C/'joints.swift','-o',exe],check=True)
        with subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)as proc:
            try:poses.run(proc,Path(work)/'crop.png')
            finally:proc.stdin.close()
            assert proc.wait()==0
    items={'N':[],'D':[]}
    for (g,i,q,r),fresh in zip(a.inputs(),a.read(P/'confirmed.json'),strict=True):
        assert fresh['window']==q['window'] and fresh['g']==g
        from rescue import parse
        r['prior']=parse(fresh['live'])
        items[g].append((i,q,r))
    stamp=time.monotonic()
    net=open_model('rfplus')
    times={'setup':time.monotonic()-stamp}
    rows=[]
    for g in 'ND':
        block,times[g]=reread(net,g,items[g],False)
        rows.extend(block)
    times['wall']=time.monotonic()-tic
    (P/'combined.json').write_text(json.dumps(rows,separators=(',',':')))
    (P/'combined-time.json').write_text(json.dumps(times,indent=1))
    print(times,flush=True)
    assert a.read(P/'combined.json')==a.read(P/'live.json')
    print('Verified identical output on fresh poses and ball reread.')
