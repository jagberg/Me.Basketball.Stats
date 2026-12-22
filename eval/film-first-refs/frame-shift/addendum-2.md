# Exp-244 addendum 2 · control at k = 25

Written 22 December 2026 after the k = 5 control and before any k = 25 run.

**k = 5 result.** N 22 and Q 9, 31 of 48, no extras. By the fixed reading both causes contribute, so find the stage first. N rose from 16 at k = 2. Q did not move from 9.

**Stage.** The Ruzzty base detector and identity step run on whole seconds only (3,324 pictures for a 3,324 s film; `one-run/verify_input.py` selects ticks where `rint(t*5) % 5 == 0`). Five frames realign the 5 Hz pass and leave that 1 Hz pass on different pictures. So k = 5 was not a full control for Q.

**Control.** k = 25 realigns 25, 5 and 1 Hz sampling alike, and still changes the start, keyframe positions and all absolute times. N and Q, pinned build.

**Reading, fixed now**, same numbers as before, out of the 47 saved matches in 48:
- At least 43: the shift itself does no harm. The k = 2 and k = 5 drops are sampling phase.
- 30 or fewer: the shift itself does harm. Withdraw the brittleness reading.
- Between: report as unresolved and compare stage outputs before any change.

shift.py's allowed list gains 25; nothing else in it changes. k = 3 and k = 4 remain held out.
