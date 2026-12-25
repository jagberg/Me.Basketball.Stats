"""The normal Maccabi run with the kit given. Usage: TOLD_KIT=light told_bench.py FILM NEW_OUTPUT"""
import os,runpy,subprocess,sys
from pathlib import Path
F=Path(__file__).resolve().parent.parent
assert os.environ.get('TOLD_KIT')in('light','dark')
real=subprocess.Popen

class Popen(real):
    def __init__(self,cmd,*a,**k):
        if isinstance(cmd,list)and str(F/'floor-run/floor_worker.py')in cmd:
            cmd=[str(F/'team-choice/told_worker.py')if x==str(F/'floor-run/floor_worker.py')else x for x in cmd]
        super().__init__(cmd,*a,**k)

subprocess.Popen=Popen
sys.path.insert(0,str(F/'empty-throws'))
if __name__=='__main__':runpy.run_path(str(F/'empty-throws/bench.py'),run_name='__main__')
