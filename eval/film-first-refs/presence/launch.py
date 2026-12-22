"""Opt-in entry: today's Ruzzty route with the presence check. The pinned launcher is unchanged."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'research-entry'))
import research
assert research.PARENT==HERE.parent
research.PROFILES={(1920,1080):('Ruzzty #42','ruzzty','presence/benchmark.py')}

if __name__=='__main__':
    research.run()
