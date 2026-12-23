# Exp-249 · cloud judge on rebounds, k = 1 · 23 December 2026

333 sheets, 16 fresh Claude sessions, rules and hashes fixed first (`plan-249.md`, `plan-249.sha256`; all matched before scoring).

| | Found of 17 | Extras |
|---|---|---|
| Build alone | 7 | 0 |
| Best small local model | 8 | 3 |
| **Build + Claude, cut-off 80 (the fixed one)** | **14** | **1** |
| Cut-off 50, beside it | 15 | 5 |
| Cut-off 95, beside it | 10 | 0 |
| Pass mark | 13 | at most 3 |

**Verdict under the plan: pass, on a development set.** k = 1 has been used throughout this work, so this is not a clean test. The side (offensive or defensive) was right on all seven added rebounds.

By game: Elites 5 of 7, Dave's Army 2 of 3, Dolphins 5 of 5 with 1 extra, Spars 2 of 2.

**Missed.** Elites 28:29.04 and Dave's Army 4:11.04 have no sheet within 1.5 s, so the proposals missed them. Elites 31:02.80, one of the three disputed cells, scored 60 and 63: a scramble where red #55 may have touched the ball first.
**Extra.** Dolphins 25:32.96, scored 92. The film references have no event there. References unchanged.

**What changed from the failed local trial.** Both the model and the view. The new sheets run 1.92 s before to 1.68 s after, so they can show the shot, the miss and the first control. The small model has not been tried on them.

**Departures.** Many judges opened sheets in batches of three or four and wrote their answers at the end. A few listed top-level folder names. None reports opening anything but its sheets and the instructions.
