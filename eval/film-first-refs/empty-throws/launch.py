"""Opt-in entry for Maccabi film. The pinned launcher is unchanged."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'research-entry'))
import research
research.PROFILES={(1280,720):('Maccabi #35','full-maccabi','empty-throws/bench.py')}
if __name__=='__main__':research.run()
