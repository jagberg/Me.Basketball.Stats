"""Opt-in entry: the presence route, tolerating a camera file with a stray frame or two.

The pinned intake wants frame count and duration to agree within half a frame. The camera can
write two packets with one timestamp (23 July 2026), which left one extra frame in 80,401. The
route times everything by frame index at 25 fps, so SLACK extra frames move a time by at most
SLACK/25 s. Every other intake rule still applies."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'research-entry'))
import research
assert research.PARENT==HERE.parent
research.PROFILES={(1920,1080):('Ruzzty #42','ruzzty','presence/benchmark.py')}
SLACK=2
strict=research.pick


def pick(stream,film):
    try:n,expected=int(stream['nb_frames']),float(stream['duration'])*25
    except (KeyError,TypeError,ValueError):return strict(stream,film)
    if .5<abs(n-expected)<=SLACK+.5:
        *profile,_=strict(dict(stream,duration=str(n/25)),film)
        print(f'Timing note: {n:,} frames over {expected/25:.2f} s, within {SLACK} frames',flush=True)
        return (*profile,n)
    return strict(stream,film)


research.pick=pick

if __name__=='__main__':
    research.run()
