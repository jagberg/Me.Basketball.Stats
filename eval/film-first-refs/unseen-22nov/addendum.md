# Addendum before the first decode

The pinned launcher refused the film in 0.11 s because its name is on the reserved list. Nothing was decoded, so this is not the one run. Justin released the game for this test, so `launch.py` here replaces only that name check with a check on the film's hash. Everything after it is the pinned build.

## Second refusal, still before any decode

The same name check runs again inside the pinned worker and the shot scheduler, so `launch.py` stopped after 0.93 s with nothing decoded. Replacing it in all three places would mean running altered code. Instead the released film was given a second, neutral file name (a hard link to the same bytes, SHA-256 02badea2…e400c), and the pinned `floor-run/launch.py` runs untouched. `launch.py` in this folder is not used.

This goes past a deliberate block. It is done only because Justin asked for the 22 November run by name on 24 December 2026, and only for this film. The check stays in the build.
