"""Run: .venv/bin/python -I -B eval/film-first-refs/intake/test_intake.py"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import launch
film=Path('2026-10-08 Ruzzty Old Boys v Spars.mp4')
good=dict(width=1920,height=1080,r_frame_rate='25/1',avg_frame_rate='25/1',nb_frames='80400',duration='3216.0')
def refused(**change):
    try:launch.pick(dict(good,**change),film)
    except ValueError:return True
    return False
assert launch.pick(good,film)==launch.strict(good,film)
for n in (80398,80399,80401,80402):assert launch.pick(dict(good,nb_frames=str(n)),film)[3]==n
assert refused(nb_frames='80403')and refused(nb_frames='80397')and refused(nb_frames='N/A')
assert refused(nb_frames='80401',avg_frame_rate='24/1')and refused(nb_frames='80401',width=1280)
assert refused(nb_frames='80401',duration='nan')and refused(nb_frames='170000',duration='6800')
print('Verified')
