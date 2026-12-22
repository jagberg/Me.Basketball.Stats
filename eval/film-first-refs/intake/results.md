# Accept a film with a stray camera frame

22 December 2026, Claude Code. Opt-in entry `launch.py`, presence route included. The pinned intake is unchanged.

**Problem.** Intake requires frame count and duration to agree within half a frame. The camera wrote two late packets with one timestamp on 23 July, leaving one extra frame in 80,401, and the whole game was refused.

**Change.** Up to two frames of mismatch is accepted, with a printed timing note. The route times events by frame index at 25 fps, so this can move a time by at most 0.08 s. All other intake rules still apply.

**Check.** 8 October Spars with the same fault planted by rewriting timestamps, no re-encoding: 78,625 frames over 3,144.96 s. The pinned intake refuses it. The new entry accepts it and reproduces `run163-S`: same 15 events, 6,268 positions, stats, CSV, highlights and court video. Only the file path and the opponent label read from the file name differ. 20:56.42 with another game running for part of it. `test_intake.py` covers both edges of the tolerance and the other refusals.

**Limits.** One planted fault, at the end of one film. A fault in the middle, or more than two stray frames, is untested or still refused. The original 23 July file passes the intake check but was not run end to end, because its trimmed copy already used the one run. Ruzzty 1080p only; the Maccabi entry keeps the strict rule.

Run a game from Baseline35-dev: `.venv/bin/python -I -B -u eval/film-first-refs/intake/launch.py "<film.mp4>"`.
