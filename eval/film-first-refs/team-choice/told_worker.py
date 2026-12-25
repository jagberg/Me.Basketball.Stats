"""The floor worker, except that the kit is given (TOLD_KIT=light|dark) instead of guessed from 18 seconds."""
import os,runpy,sys
from pathlib import Path
F=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(F.parents[1]))
import run as app
kit=os.environ['TOLD_KIT']
assert kit in('light','dark')
guess=app.decode

def decode(video,exe,light,probe,hw):
    return kit=='light' if probe else guess(video,exe,light,probe,hw)

app.decode=decode
if __name__=='__main__':runpy.run_path(str(F/'floor-run/floor_worker.py'),run_name='__main__')
