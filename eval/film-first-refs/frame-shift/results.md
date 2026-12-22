# Exp-244 · Same games, shifted by a few frames · result

22 December 2026, Claude Code. [Plan, frozen first](plan.md) · Controls: [k = 5](addendum.md), [k = 25](addendum-2.md), [k = 50](addendum-3.md) · [Frozen hashes](frozen.sha256)

**The build is not phase-stable.** Repeating the first coded frame k times leaves every source pixel unchanged and only moves which frames are sampled.

| Shift | Games | Matched | Extra | Stats score |
|---|---|---:|---:|---:|
| none, saved result | all four | 80 of 81 | 2 | 8.75 |
| [k = 2](k2-base.txt) | all four | 49 of 81, 4 with a wrong detail | 3 | 3.75 |
| [k = 5](k5-control.txt) | The Elites, Dolphins | 31 of 48 | 0 | |
| [k = 25](k25-control.txt) | The Elites, Dolphins | 34 of 48, 2 with a wrong detail | 0 | |
| [k = 50](k50-control.txt) | Dolphins, Spars | 36 of 36 | 1, also in the saved result | |

k = 50 realigns every Ruzzty sampling step and the route's own re-encode, and all 36 plays return. So the shift does no harm by itself, and 8.75 holds only on the exact frames the rules were written on.

## Limits

- Same games, players, gyms and labels. Doing well here is necessary for a new game and does not show the build works on one.
- The k = 50 control covers the Ruzzty route only.
- k = 3 and k = 4 are held out until a change is frozen.
- Run logs, films and caches stay local.
