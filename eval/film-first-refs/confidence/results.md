# Exp-280: a confidence for each stat and a list of clips to check

**The method fixed beforehand fails. A version with three extra runs looks useful but is not proven.** Held out by game, on shifts 3 and 4 (83 mistakes, 56 stats):

| | Mark | One extra run (the method) | Three extra runs (reported beside it) |
|---|---|---|---|
| Mistakes inside 30 clips a game | 70% | **61%** | 80% |
| Inside 10 clips | | 47% | 60% |
| Ranking of stat confidence | 0.70 | **0.56** | 0.71 |
| Squared error, against 0.195 for the usual rate | lower | **0.213** | 0.144 |

- **What carries it is agreement between runs of the same film started a frame apart.** On shifts 1 and 2, plays both runs credited were right 80 of 82 times; field goals only one run credited, 5 of 11. Evidence inside one run reached 41% of mistakes at 30 clips on shifts 1 and 2; one extra run took that to 64%.
- **The percentages are not usable.** With one extra run, four stats rated 80% or more were all wrong. On the unshifted games three extra runs rate 14 stats under 20% although 12 are right. The tool therefore shows labels: "looks solid" was right 7 of 7 times with three extra runs (2 on shifts 3 and 4, 5 unshifted), a small count.
- **Weakest:** turnovers, 5 of 9 reached even with three extra runs. Assists, steals and blocks are not rated: at most one known play each.
- **Blind spot:** runs can share a mistake. If all follow the wrong team, as on 22 November, this will not notice.
- **Limits:** same four games throughout, and shifts 3 and 4 are now used. Each game's shifted runs are near copies, so 83 mistakes are far fewer independent ones. In the three-run test, shifts 1 and 2, on which choices were made, serve as extra runs.

`check.py` is the trial tool. It needs four finished runs, writes labels and 8-second silent clips, changes no stat and sends nothing. Tried on 6 December and 22 October, in about 15 s each. Whether a second look at the clips corrects the stats is untested. No app or grade change.
