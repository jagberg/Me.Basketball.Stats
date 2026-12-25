"""Choose today's opt-in route. Do not change either the watcher or fallbacks."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'research-entry'))
import research
assert research.PARENT==HERE.parent
research.PROFILES={(1280,720):('Maccabi #35','full-maccabi','empty-throws/bench.py'),
                   (1920,1080):('Ruzzty #42','ruzzty','timing-views/benchmark.py')}

if __name__=='__main__':
    research.run()

