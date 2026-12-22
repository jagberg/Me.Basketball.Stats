"""Pinned timing-views worker plus one check that the followed player is really there."""
from pathlib import Path
import runpy,sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[2])]
import presence
presence.install()
film,folder=Path(sys.argv[1]).resolve(strict=True),Path(sys.argv[2]).resolve()
try:
    runpy.run_path(str(HERE.parent/'timing-views/benchmark.py'),run_name='__main__')
except Exception:
    # The release scan can fail on an empty schedule before the link verdict is collected.
    # The worker pool has joined by now, so the verdict is on disk if linking finished.
    note=presence.verdict(folder)
    if note is None or note['confirmed']:raise
    presence.report(film,folder,note)
