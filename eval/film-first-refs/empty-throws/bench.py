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
    with ThreadPoolExecutor(2,thread_name_prefix='possession')as pool:
        official=pool.submit(self.series,[105,106,107],engine)
        # The packet needs the drive route, so wait for it before asking whether the throw list is empty.
        official.result()
        done=subprocess.run([sys.executable,'-I','-B',str(F/'empty-throws/empty.py'),str(self.src),str(self.out),
                             str(self.out/'turnover-candidates.json')],stdin=subprocess.DEVNULL).returncode
        if done==3:
            self.series([100,101,102],engine)
            contest=pool.submit(self.series,[104],engine)
            self.series([103],engine)
            contest.result()
            subprocess.run([sys.executable,'-I','-B',str(p.ROOT/'collect.py'),str(self.src),str(self.out)],stdin=subprocess.DEVNULL,check=True)
        elif done:raise RuntimeError('empty throw check failed')
    return dict(stages=sorted(self.progress,key=lambda x:x['start']),calls=sum(r['rf']for r in self.progress),
                source=hashlib.sha256(Path(p.__file__).read_bytes()).hexdigest(),
                peak_worker=max(r['peak']for r in self.progress))


p.Work.finish=finish
if __name__=='__main__':runpy.run_path(str(F/'floor-run/bench_floor.py'),run_name='__main__')
