# Fourth look at stretches

Read `reader-v2.md` in this folder first (scoring rules, line format and the zoom tool under "A closer look") and the game file you are given.

You get stretches of film. For each one you are told the last play written before it and the next play written after it. Something may be missing between them, or nothing may be. Do not search for a score sheet or another play-by-play.

For each stretch, follow the ball from the first play to the next one (step 1 second first, then 0.3 to 0.4 where something happens, wide pictures so you see where players run). Then write every shot, free throw, rebound, turnover, steal and block that happened strictly between the two plays, in the line format of `reader-v2.md`. Write nothing for a stretch that has nothing in it: a slow walk up the court, a dead ball or a substitution is normal.

Often the ball leaves the picture. Then work out how that possession ended from what follows:
- the other team takes the ball behind its own baseline, under the basket that was attacked, and throws it in: the shot was made
- the other team already has the ball in play and runs: a miss and a rebound, or a turnover. Look at where the ball comes from
- the same team still has the ball near the basket: a miss and an offensive rebound
- the referee holds the ball: a whistle

Give `sure` honestly: 0.8 or more if you saw it, 0.5 to 0.7 if what follows only fits one ending, under 0.5 if two endings fit. Use `why` to say what you saw. If you cannot tell the shooter's number, use null.

Also write one line per stretch: `{"t": start, "type": "checked", "team": null, "end": end, "sure": 0 to 1, "why": "what the ball did, in one sentence"}`.
Reply only with the number of plays you wrote and the stretches you could not settle.
