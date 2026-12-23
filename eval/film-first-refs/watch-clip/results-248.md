# Exp-248 · cloud judge at k = 2, scored once · 23 December 2026

280 sheets, 14 fresh Claude sessions, rules and hashes fixed first (`plan-248.md`, `plan-248.sha256`; all hashes matched before scoring).

| | Found of 55 | Extras |
|---|---|---|
| Build alone | 37 | 3 |
| **Build + Claude, cut-off 80 (the fixed one)** | **50** | **8** |
| Cut-off 50, beside it | 50 | 9 |
| Cut-off 95, beside it | 50 | 5 |
| Pass mark | 47 | at most 5 |

**Verdict under the plan: not proven.** Enough shots, too many extras. Cut-off 95 would have passed, but it was not the one chosen, so it does not count as a pass. k = 2 is now used.

By game: Elites 14 of 16 + 2, Dave's Army 15 of 15 + 3, Dolphins 10 of 13 + 1, Spars 11 of 11 + 2.

**Still missed:** Elites 4:18.56 (clip judged 9) and 25:24.44; Dolphins 16:19.80, 41:36.24 and 42:21.30. Only the first had a clip scored below the cut-off within 1.5 s; the other four had no such clip or were not joined.

**The eight extras**
- From the build: Elites 15:26 (fouled), Dave's Army 6:14 (disputed) and 26:51.
- Spars 51:50, disputed: Justin does shoot; the question is whether time had expired.
- Spars 35:54: Justin ruled it an intercepted pass.
- Dolphins 15:32: earlier review settled it as a pass off his hands.
- Elites 42:32 and Dave's Army 42:20: nothing in the film references. I looked at both sheets. In Elites 42:32, #35 with both sleeves lands with arms up, the ball is in flight and the referee signals a three. This may be a real attempt the references lack. The other is less clear. The score and references are unchanged; both need a film check.

## Gemini Helium (High) on the 40 k = 1 sheets

Through Google's command-line tool on Justin's subscription, four batches of ten. The logs show it opened only the sheets.

| Judge | Ranking | Real shots found with 0 false | At cut-off 50 |
|---|---|---|---|
| Claude | 0.991 | 12 of 13 | 12, 1 false |
| Gemini Helium | 0.974 | 12 of 13 | 12, 1 false |
| Both small local models | 0.858 | 2 of 13 | |

Both miss Elites 4:18.56. Helium's false call is Spars 35:54, the pass above. The weekly allowance went from 100% to 59% over the 40 sheets, so a game of about 70 sheets would use roughly 70% of a week at this setting. Lower settings were not tried. "Auto" is not offered in this tool and was not tested.
