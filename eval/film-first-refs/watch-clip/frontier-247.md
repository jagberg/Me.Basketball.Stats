# Blind trial of a cloud vision model · 23 December 2026

Justin approved sending still frames from about 40 moments to Claude in the cloud for this trial only. The app stays offline and unchanged.

**Set.** k = 1. All 13 real shots that the build misses and that have a usable clip, plus 27 moments drawn at random (seed 2473) from 146 others, without using any model's score. The three disputed plays, near misses in time, fouled shots and the first 8 s are left out. The key was hashed before judging: `5f821842…`.

**Judges.** Two fresh Claude sessions, 20 sheets each: ten pictures and up to five close views, the same clips the small models saw. They were told his shirt number and knee sleeves, and that the marker can jump. They report opening nothing but the sheets.

| Judge | Ranking | Real shots found with 0 false | with 1 false | with 3 false |
|---|---|---|---|---|
| First small model | 0.823 | 3 of 13 | 9 | 9 |
| Both small models | 0.858 | 2 of 13 | 8 | 9 |
| Claude, cloud | **0.991** | **12 of 13** | 12 | 13 |

At an even cut-off of 50, Claude finds 12 of 13 with 1 false. The miss is Elites 4:18.56, scored 36, where he and a team-mate overlap at release. The false call is Dave's Army 10:33.48, scored 66, shooter hidden in a crowd.

**Limits.** Only 13 real shots. No false calls among 27 at the strict cut-off still allows about 1 in 10, which would be up to about 15 across the 146. Three missed shots had no usable clip and are not in the set. k = 2 was not touched. Shots only: rebounds and the rest are untested.

Files: `frontier.py`, `out/frontier-key.json`, `out/frontier-a.json`, `out/frontier-b.json`.
