"""The pinned Maccabi run, except that an empty throw list ends that route instead of crashing."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,runpy,subprocess,sys
F=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(F/'camera-run'),str(F.parents[1])]
import bench_camera
from whole import pipeline114 as p


def finish(self,engine):
    self.series([91,92,94,95,96,99],engine)
    # Stages 100 to 104 only follow the throws stage 99 schedules, and crash when it schedules none.
    # The file guard keeps this process out of the stage folders, so a separate one looks.
    code=subprocess.run([sys.executable,'-I','-B',str(F/'empty-throws/empty.py'),str(p.target(self.src,self.out,99)/'gates.json')],
                        stdin=subprocess.DEVNULL).returncode
    if code not in(0,3):raise RuntimeError('empty throw check failed')
    throws=code==3
    with ThreadPoolExecutor(2,thread_name_prefix='possession')as pool:
        official=pool.submit(self.series,[105,106,107],engine)
        if throws:
            self.series([100,101,102],engine)
            contest=pool.submit(self.series,[104],engine)
            self.series([103],engine)
            contest.result()
        official.result()
    assert len({x['name']for x in self.progress})==sum(len(x[1].split())for k,x in p.STAGES.items()if throws or not 100<=k<=104)
    tail=[str(p.ROOT/'collect.py'),str(self.src),str(self.out)]if throws else[str(F/'empty-throws/empty.py'),str(self.src),str(self.out),str(self.out/'turnover-candidates.json')]
    subprocess.run([sys.executable,'-I','-B',*tail],stdin=subprocess.DEVNULL,check=True)
    return dict(stages=sorted(self.progress,key=lambda x:x['start']),calls=sum(r['rf']for r in self.progress),
                source=hashlib.sha256(Path(p.__file__).read_bytes()).hexdigest(),
                peak_worker=max(r['peak']for r in self.progress))


p.Work.finish=finish
if __name__=='__main__':runpy.run_path(str(F/'floor-run/bench_floor.py'),run_name='__main__')
