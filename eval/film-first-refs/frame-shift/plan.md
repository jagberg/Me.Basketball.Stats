# Exp-244 · Same games, shifted by a few frames

Claude Code, 22 December 2026. Written and hashed before any shifted film was run.

**Why.** The saved build matches 80 of 81 reviewed events and scores 8.75 on the four games its rules were written on. All three wrong cells are disputed rulings, so that score cannot measure further progress. Published 2026 systems on professional broadcasts report far lower who-did-what accuracy (BasketEvent F1 0.682; its follow-up play-by-play event F1 45.9). A measure is needed that has room to move and that nobody has tuned against.

**Idea.** The route looks at every fifth frame for its first pass. Repeat the first coded frame k times at the front of a film and every later pixel is unchanged but lands on a different sampling phase. The true events are the same, k/25 s later. A build that has learned the game should give the same answers. A build that has learned the frames will not.

**Nearest prior work.** The disruption study rebuilt the links and controller at every sampling phase from saved boxes, for control only. Crop tests shifted single windows by up to two frames. No full film has been rerun at another phase, and no box score has been scored that way.

**Inputs.** The four development films, lossless, k = 2 for all four first. k = 1 may be used for development after that. **k = 3 and k = 4 are held out**: no run, look or score until a change is frozen.

**Measures**, all on the frozen references with k/25 s subtracted from predicted times and the scorer unchanged:
1. Events matched, missed, wrong and extra, pooled over ten stats and per game.
2. The 0.25-per-cell score, reported beside 8.75 and never replacing it.
3. The 24 + 24 protected attempts: how many survive.

**Reading, fixed now.** If the four shifted games keep at least 77 of 81 matches with at most 4 extras, the build is phase-stable and this measure has no room either. Otherwise the drop is the measured brittleness and becomes the thing to improve, on k = 1 and 2, and confirmed once on k = 3 and 4.

**Limits.** Same games, players, gyms and labels. Doing well here is necessary for a new game and does not show the build works on one.
