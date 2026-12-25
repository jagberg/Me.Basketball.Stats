# Exp-281: choosing #35's team. Automatic choice and given shirt both miss their marks; a wrong-team warning works on saved runs

| Step | Result | Mark |
|---|---|---|
| Kit from knee sleeves, 29 November and 6 December | right on 8 of 8 shifted runs, and on all 48 sixths | met |
| Same fixed rule on 22 November | "unsure", in all six parts | **missed** |
| 22 November with the kit given as light | 6 points credited; the league's clip names give 15 | within 3: **missed** |

- **Cause of the wrong team:** `run.py` calls a kit light only if an 18-second sample also holds enough red. Newtown wore blue, so it fell back to dark. A note by another session reached the same mechanism separately (`player-tracking-sources.md`).
- **Why it stays unsure:** both teams wear blue on 22 November. Both pass the light-shirt test and blue shorts pass as sleeves: 2,626 pictures with one sleeved body, 1,631 with several. Learning the film's own shirt colours (`colours.py`) did not separate them.
- **Given the right shirt:** 8 shots and free throws credited instead of 37, and 6 points instead of 28. Whether those 8 are his was not checked on film. No rebound, turnover, steal or block was credited, as before. This film is no longer unseen, so there is no score. Stopping the wrong team removes most false credits but does not find his plays.
- **Warning (`guard.py`):** compares the kit a finished run followed with where the sleeves are. It flags the 22 November wrong-team run and passes 8 of 8 others. It was written after seeing that failure, so it needs a new game. It cannot tell two blue teams apart: it calls the given-light run supported.
- **Not in the normal command.** No app, scorer, reference or grade change. `told_bench.py` is a trial entry.

Next: separate two similar kits by player (number and body) and not by shirt colour. Then find why so few of his plays survive when both teams pass as his.
