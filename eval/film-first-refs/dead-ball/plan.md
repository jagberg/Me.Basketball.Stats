# Exp-275: the packaged dead-ball check, end to end

Exp-273 and Exp-274 used trial scripts. This runs the packaged version, `live.py` and `question.md`, once over all four development games. Two things differ from the trials: no marker on our player, and one fixed procedure for every game.

- Procedure: one read of every credited field goal. Plays at 30 or more get two more reads by two other judges at new moments, mixed with at least four others from the same game. Not counted when the mean of the three reads is 60 or more. No other setting.
- Pass: 9.00 or more on the original films with the unchanged scorer, no game lower than today, no reference field goal removed.
- If it passes, this exact version is locked by hash. The app, the pinned build and the 24-shot lists stay unchanged, and the check stays off unless someone runs it.
