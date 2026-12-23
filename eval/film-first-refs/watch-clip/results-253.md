# Exp-253 · Gemini Helium at its low setting, as the judge · development check · 23 December 2026

Justin asked whether Gemini on their subscription could replace Claude, at 1 to 2 games a week. 80 sheets sent through Google's command-line tool, in batches of ten; the logs show no file opened other than the sheets. These are used sheets, so this is not a test.

**Shots, the same 40 k = 1 sheets as before (13 real)**

| Judge | Ranking | Found with 0 false | At cut-off 80 | Weekly allowance used |
|---|---|---|---|---|
| Claude | 0.991 | 12 | 12, 0 false | n/a |
| Helium High | 0.974 | 12 | 12, 1 false | 41% |
| Helium Low | 0.986 | 12 | 12, 1 false | 11% |

All miss Elites 4:18.56. The false call is Spars 35:54, the intercepted pass.

**Rebounds, 40 k = 4 sheets: 9 real, all 21 others Claude scored 20 or more, 10 random easy ones (seed 253)**

| Judge | Ranking | At 50 | At 80 | At 90 | Side right |
|---|---|---|---|---|---|
| Claude | 0.939 | 9, 6 false | 5, 1 false | 3, 0 false | 8 of 9 |
| Helium Low | 0.953 | 9, 5 false | 8, 5 false | 6, 1 false | 4 of 9 (3 wrong, 2 unclear) |

The set was chosen from Claude's scores, so it is hard on Claude and the comparison is not even. Two of the ten easy sheets scored 88 with Helium; over a full game that could mean many false rebounds at 80. Cut-off 90 is picked in hindsight.

**Allowance.** Shots about 0.28% a sheet, rebounds about 0.33%. A game has about 78 shot and 82 rebound sheets, so about 48% of a week: two games at most, with nothing to spare. Shots alone would be about 22%.

**Reading.** Helium Low is good enough to replace Claude on shots, subject to a full-game run. On rebounds it finds them but tells offensive from defensive poorly and needs its own cut-off. No app or grade change.
