"""Shared pipeline ending on saved Maccabi runs. Stages are stubbed; the gate files, empty-list writer and file guard are real."""
from pathlib import Path
import json,subprocess,sys,tempfile
from unittest.mock import patch
F=Path(__file__).resolve().parent.parent;import importlib.util as u
# Loaded under its own name, as other folders also have a bench.py.
spec=u.spec_from_file_location('entry',F/'empty-throws/bench.py');bench=u.module_from_spec(spec);spec.loader.exec_module(bench)
p=bench.p


def go(out):
    src=out.with_name(out.name[:-len('.losses')]);w=p.Work.__new__(p.Work);w.src,w.out,w.progress=src,out,[];ran=[];real=subprocess.run
    def series(keys,engine=None):
        for k in keys:
            ran.append(k);w.progress+=[dict(name=f'{k}-{x}',start=k,rf=0,peak=0)for x in p.STAGES[k][1].split()]
    w.series=series;series([89]);packet=[]
    def run(cmd,**kw):
        name=Path(cmd[3]).name
        if len(cmd)==5:return real(cmd,**kw)
        if name=='empty.py':
            with tempfile.TemporaryDirectory()as t:
                cmd=[*cmd[:-1],str(Path(t)/'c.json')];real(cmd,**kw);packet.append(json.loads(Path(cmd[-1]).read_text())['candidates'])
        else:packet.append(name)
    with patch.object(bench.subprocess,'run',run):w.finish(None)
    return sorted(ran),packet[0]


if __name__=='__main__':
    if len(sys.argv)==2:
        import whole
        out=Path(sys.argv[1]);src=out.with_name(out.name[:-len('.losses')])
        whole.restrict(src/'film.mp4',src,out)
        ran,packet=go(out);full=sorted(p.STAGES);none=ran!=full
        assert (packet=='collect.py')if not none else ran==[k for k in full if not 100<=k<=104]and isinstance(packet,list)
        print('EMPTY'if none else'NORMAL');sys.exit()
    from concurrent.futures import ThreadPoolExecutor
    runs=[o for o in sorted(p.HOME.glob('*.losses'))if(p.target(o.with_name(o.name[:-7]),o,107)/'ruling.json').exists()]
    ask=lambda o:subprocess.run([sys.executable,'-I','-B',__file__,str(o)],capture_output=True,text=True)
    with ThreadPoolExecutor(4)as pool:done=list(pool.map(ask,runs))
    for o,d in zip(runs,done):
        if d.returncode:sys.exit(f'{o.name}\n{d.stderr[-600:]}')
    kinds=[d.stdout.split()[-1]for d in done];assert {*kinds}=={'EMPTY','NORMAL'}
    print('Verified',kinds.count('NORMAL'),'normal and',kinds.count('EMPTY'),'empty runs behind the file guard')
