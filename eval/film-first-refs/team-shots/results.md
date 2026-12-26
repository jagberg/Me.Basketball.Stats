# Exp-283: whole-team shots against the season sheet. Fail: one of four unseen games passes

26 December 2026. Marks from the [plan](plan.md): tries within 15% of the sheet, makes within 3, all four games. The [rule was frozen](frozen.md) before the films were opened, and each was run once. Tries are field goals plus free throws.

| Unseen game | Court | Tries, app / sheet | Makes, app / sheet | Result |
|---|---|---:|---:|---|
| 15 October | new to the model | 1 / 83 | 1 / 25 | fail |
| 5 November | A, known | 53 / 67 | 21 / 22 | fail on tries |
| 26 November | new to the model | 36 / 69 | 14 / 27 | fail |
| 3 December, full-quality film | A, known | 67 / 71 | 17 / 17 | pass |

| Tuning game, judged by a model taught on the other three | Tries | Makes |
|---|---:|---:|
| 3 September (court A) | 65 / 74 | 26 / 26 |
| 17 September (court B) | 62 / 69 | 19 / 27 |
| 8 October (court A) | 70 / 70 | 26 / 16 |
| 22 October (court B) | 65 / 79 | 18 / 24 |

- **It does not carry over to a new court.** On 15 October the model called 1,001 of 1,017 ball paths "not a shot". On 26 November only 92 ball paths were found.
- **Film quality is not separated from court.** 5 November is a smaller copy on court A and loses tries; 3 December is full quality on court A and passes. That is one game each.
- **Which end is Ruzzty's** was clear only on 15 October. On the other three the two kit cues disagreed and the stronger one decided. On 5 November and 3 December the other team's makes fit its points, which supports the choice. It is not proof.
- **Camera lag:** on court B some fast breaks finish with the basket out of the picture.
- **Make or miss:** 24 of 253 labelled tries wrong when held out. Balls dropping in front of the net are still called makes on 8 October. Labels are one judge's; those marked `seen_score` were made after seeing the model's score.
- **Equal totals are not equal shots.** The sheet has no times, so a miss and a false count can cancel out. 17 of 17 does not mean 17 right.
- **Earlier methods dropped:** ball colour below the rim (14 of 86 wrong), a colour-free streak (15), both (18), correcting for camera lean (26 to 28).

Not used in the app. No change to #42's stats or the 9.00. These four films are now tuning games. 19 November and 24 September are still unopened. Next: label tries from the two new courts, and make the ball finder work there.
