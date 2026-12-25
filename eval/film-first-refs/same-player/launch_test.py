from pathlib import Path
from unittest.mock import patch
import hashlib,sys,json,subprocess,tempfile,os
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import with_labels as route
import test_entry as old
assert old.ROOT==ROOT.parent/'research-entry'


def check():
    assert __debug__
    for line in (ROOT/'audit-lock.sha256').read_text().splitlines():
        digest,name=line.split('  ',1)
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    for g,film,n,unused in old.source_cases():
        worker=ROOT.parent/('empty-throws/bench.py'if g in 'ND'else'timing-views/benchmark.py')
        for command in (ROOT/'Run.command',route.APP/'Research-floor.command'):
            arg=film if command.parent==ROOT else os.path.relpath(film,ROOT)
            z=subprocess.run([command,'--check',arg],cwd=ROOT,text=True,capture_output=True,timeout=15,check=True)
            assert str(worker)in z.stdout and f'{n:,} frames'in z.stdout
        p=route.research.plan(str(film))
        assert p.worker==worker and p.n==n and not p.directory.exists()
        assert Path(p.argv()[0]).samefile(route.APP/'.venv/bin/python')
        assert p.argv()[1:]==['-I','-B','-u',str(worker),str(film.resolve()),str(p.directory)]
        with patch.object(route.research,'plan',return_value=p),patch.object(route,'publish')as pub,patch.object(route.subprocess,'run')as call:
            pub.return_value=p.directory/'replay.html'
            route.run(film)
            assert call.call_count==1
            args,kw=call.call_args
            assert args==(p.argv(),)and kw['check']and kw['cwd']==route.APP
            assert all(kw['env'][i]=='1'for i in ('HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE','HF_HUB_DISABLE_TELEMETRY'))
            if g in 'ND':pub.assert_called_once_with(p.directory)
            else:pub.assert_not_called()
            pub.reset_mock()
            call.side_effect=subprocess.CalledProcessError(2,p.argv())
            try:route.run(film)
            except subprocess.CalledProcessError:pass
            else:raise AssertionError('worker failure ignored')
            pub.assert_not_called()
            assert not p.directory.exists()
    with tempfile.TemporaryDirectory()as tmp:
        root=Path(tmp)
        b=root/'baseline-benchmark.json'
        for status,name in [('partial','index.html'),('complete','other.html')]:
            b.write_text(json.dumps(dict(status=status,report=str(root/name))))
            try:route.publish(root)
            except ValueError:pass
            else:raise AssertionError('bad manifest')
        b.write_text(json.dumps(dict(status='complete',report=str(root/'index.html'))))
        (root/'index.html').write_text('uncalibrated')
        assert route.publish(root)==root/'index.html' and not(root/'replay.html').exists()
    print('Verified both launchers on four development inputs, worker isolation and refusal paths')


if __name__=='__main__':check()
