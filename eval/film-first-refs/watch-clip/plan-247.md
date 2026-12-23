# Exp-247 · Closer clips, all four games, one clean test at k = 2

Claude Code, 23 December 2026. Written while the closer Ruzzty clips were running and before any was scored. No Maccabi clip had been run.

**Known already (k = 1, seen).** With half-time left out the wide clips rank true Ruzzty shots at 0.96. Three rewordings of the question did not improve that. The lost shots are plain to the eye, but in several the marker jumps to another player and he is small in the picture.

**Change.** Crop follows him, about 2.8 body heights wide. Ruzzty marker comes from the cheapest path through all nearby bodies (`close.py`). Maccabi clips come from Codex's label-free moment lists (`cut.py`, 175 clips cover 31 of 31 shots). Same model, same question, ten pictures 0.2 s apart. Maccabi moments are timed at the rim, so those clips run from 1.8 s before to the moment itself.

**Choosing on k = 1.** Views, averages and cut-offs may be chosen here. For each game the cut-off must come from the other three games, or from the other game of the same league.

**First look at Maccabi, fixed now.** Ranking of true shots over other moments, half-time included because Maccabi has no break estimate yet: 0.90 or more says the signal carries to a second league and kit. Below 0.80 says it does not.

**Clean test.** When the recipe is fixed I hash it, cut k = 2 clips and score them once. Joined with the build's own credits, over all 55 shots and free throws at k = 2 (the build alone finds 37 with 3 extras):
- Pass: at least 47 found with at most 5 extras.
- Fail: fewer than 43, or more than 10 extras.
The same plays appear at both shifts, so this tests stability and the frozen cut-offs, not a new game.
