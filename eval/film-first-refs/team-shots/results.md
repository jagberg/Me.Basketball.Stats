# Exp-283 so far: whole-team shots. Tries are close at one gym, makes are not good enough

26 December 2026. Tuning games only. No check game has been opened by analysis code for this test, apart from the earlier 3 December run named in the [plan](plan.md).

| Ruzzty | Tries, app / sheet | Makes, app / sheet |
|---|---:|---:|
| 3 September | 70 / 74 | 30 / 26 |
| 17 September | 58 / 69 | 9 / 27 |
| 8 October | 75 / 70 | 23 / 16 |
| 22 October | 57 / 79 | 14 / 24 |

Marks are tries within 15% and makes within 3. Tries meet it on 3 September and 8 October. Makes meet it on none. Tries include free throws. The false-try filter was set on the same four games. The make rule for each game was taught on the other three.

- **Works:** half-time from the dip in people on screen, and each team's end from defenders standing nearer the basket (`count.py`; the end was tested in a scratch script and is the same way round in all four games). Both agree with #42's known October shots.
- **Works:** a close-up of the basket through the whole game (`watch.py`). The second gym has side baskets, and the old search often followed one. Tries there rose from 48 to 59 and from 35 to 58 before the false-try filter.
- **Labels:** 120 random tries judged by Claude from picture strips, without seeing the app's call (`labels.json`): 28 makes, 58 misses, 19 not shots, 15 unclear. One judge, so they are not a protected reference.
- **Make or miss fails:** 14 of 86 clear tries wrong. Rejected: a colour-free streak through the net (15 wrong), both together (18), and correcting for the camera's lean (26 to 28).
- **Not measured:** three-pointers, who shot, and the other team's attempts, which the sheet does not list.
- **Matching totals do not prove matching shots.** The sheet has no times.

Next: teach a small picture model on more labelled strips. Run the check games only after it is frozen. No change to #42's stats, the app or the 9.00.
