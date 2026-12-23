# Exp-266: lightly altered copy as an extra look. No gain, and two weaknesses for new games

**5.50 with the altered look added, 5.50 without. The bar was 6.00.** Three of four games finished; 6 December crashed, so this covers The Elites, Spars and Dolphins only, with December pooled from its four plain phases. The plan was written before the run but its hash was never locked.

| Game | Plain k = 3 credits | Altered k = 3 credits | New in the altered run |
|---|---:|---:|---|
| The Elites | 18 | 4 | 2 free throws |
| Spars | 6 | 1 | none |
| Dolphins | 4 | 2 | none |

At "seen by at least two looks" the altered copy lifts 4.00 to 4.50, still below 5.50.

## Weakness 1: the ball colour rule

The change was mild: mean difference 2 to 3 levels of 255, no clipping, same range and colour tags. On The Elites the player boxes barely move (103,905 to 101,922), but colour ball candidates in `work/balls.npy` fall from 253,250 to 168,668 and near-rim ball paths from 48 to 20. The original film gives 253,266. A game filmed in different light or with other camera settings could lose plays the same way. This is measured on one game's saved arrays; that the colour rule causes all of the later loss is an inference, not tested. It does not explain the frame-shift losses, where the candidate count is unchanged.

## Weakness 2: a crash when there is nothing to check

December stopped in `after-release/observe.py` line 78 with `Scheduled 0 0`, then `ValueError: not enough values to unpack`. When no throw qualifies for the turnover stage, the app stops with no report. No app code has been changed.
