# Baseline35 first control under occlusion

21 December 2026 · M1 Max · Local research only

**34 of 39 reviewed first recipients matched, up from 30.** The two previously wrong recipients now match. Five cases remain unresolved. The method also proposes catches on four of five reviewed loose-ball encounters. It stays out of automatic reports. The four-game stats rubric remains **8.75/10**, product **7/10**. The sealed game was untouched.

## What changed on film-reviewed plays

| Selected reference | Prior matches | New matches | Wrong before → after | Unresolved now |
|---|---:|---:|---:|---:|
| Original seven | 6/7 | 7/7 | 0 → 0 | 0 |
| Earlier group of 20, 16 judgeable | 11/16 | 13/16 | 1 → 0 | 3 |
| Later group of 20, 16 judgeable | 13/16 | 14/16 | 1 → 0 | 2 |

A match requires the marked recipient within 23 pixels mean head error, at least two comparable observations, a six-pixel lead over the nearest rival when measured, and onset within 0.16 seconds of the reviewed interval. The 39 judgeable windows have distinct game and contact pairs. The supplementary groups were selected from existing proposals. All eight cases with unknown recipients still have proposals. No reviewer can score those as right or wrong from the available marks.

The 34/39 result is 87.2% with a descriptive exact 95% binomial interval of 72.6–95.7%. These cases influenced the rules. That interval does not account for selection, tuning or correlation between plays. It cannot estimate full-game recall, precision of credited rebounds, or accuracy in another venue.

| Proposed onset | Prior verdict | Evidence behind the change |
|---|---|---|
| 29 Nov 05:01.16 | Wrong person | Two wrist observations and six direct head observations. The ball slowed close to another body in multiple tight views. |
| 29 Nov 28:29.08 | Withheld | Two wrist observations, four direct head observations. Both hands approached before a visibility gap. The reviewed #35 interval was 28:28.96–28:29.16. |
| 29 Nov 33:17.32 | Unresolved | Wrist support and a change in velocity agreed in the same interval. |
| 6 Dec 23:24.28 | Wrong person | The ball continued down past an earlier reach, then rose toward the later catch. Image motion alone does not establish a floor bounce. |

The first group includes the three December #35 matches at 04:11.04, 23:34.08 and 44:47.20. All held. The other matches include teammates and opponents. No identity, shot eligibility or possession credit was added. Multiple crops of the same frame share errors.

## Why it stays experimental

The new rule uses a majority of six small changes to ball position or timing to check each proposed replacement. Complete agreement retained only 30/39. Dropping each fifth frame in turn brought back some errors. The missed November catch survived only two of the five dropout phases. The flight extension reached 35/39 once, but also changed three proposals on time-reversed trajectories and failed every dropout phase. It was rejected.

On the 227 automatic windows, proposals increased from 96 to 99. Grouping by game, rim, onset within four frames and agreeing head tracks reduced these to 91 and 93 distinct proposals. Two new December windows described the same catch. The grouping is a duplicate check, not a verified play count.

| Earlier reach test | Near 78 holds | Near 5 loose contacts | Near 8 uncertain contacts |
|---|---:|---:|---:|
| Previous | 13 | 4 | 2 |
| Small-shift majority | 14 | 4 | 2 |
| Also require three direct head samples | 8 | 0 | 1 |
| Require later wrist evidence in two views | 6 | 0 | 0 |

Near means three frames before through ten frames after the separate reach mark. The first two rows each reached 6/51 holds and 3/4 loose contacts on examples more than seven seconds from the first-control sheets. The three-head gate kept only 19/39 correct recipients. Requiring later wrist evidence kept 13/39. Four loose alerts in five have an exact 95% interval of 28.4–99.5%. These counts measure timing overlap, not confirmed wrong player credits.

## Direct ball measurements

Only post-contact marks with visible ball positions in matched windows enter this comparison. There were 400 distinct marked game frames, 116 missing ball labels, one excluded frame and one unmatched window. A direct hit is within 12 working pixels. The alternatives use the strongest class-1 detection at score 0.30 or higher. Agreement requires separation at most 12 pixels. Gap completion accepts only a measured detection consistent with surrounding points.

| Method | Hit | Wrong | Missing |
|---|---:|---:|---:|
| Existing selected long path | 348 | 2 | 50 |
| Wide RF-DETR | 314 | 12 | 74 |
| Tight RF-DETR | 280 | 72 | 48 |
| Wide DEIM | 265 | 21 | 114 |
| RF-DETR corroborated by DEIM | 244 | 1 | 155 |
| Existing path with guarded wide RF additions | 349 | 2 | 49 |
| Existing path with guarded DEIM additions | 349 | 2 | 49 |

Moving the old path by eight frames produced 25 and 36 hits. Each fill alternative gained one marked position and neither improved the recipient comparison before the two-hand rescue. The selected path includes temporal selection, while the detector rows are frame-local. The table compares candidate uses in this workflow, not intrinsic model quality.

## Ruzzty transfer

The 348 Spars and Dolphins windows use a near-player schedule. The 462 Whatever and Aces windows use rim cues. The two schedules have different selection effects. Count only anonymous wrist co-motion that survives a cadence check, rejects a matching displaced trajectory and coincides with a change and fall in speed. The last two columns rerun the dual-detector rule after shifting the ball earlier or later by eight frames.

| Game | Windows | Existing path | RF | DEIM | Both | Earlier | Later |
|---|---:|---:|---:|---:|---:|---:|---:|
| Spars | 217 | 23 | 18 | 21 | 13 | 2 | 1 |
| Dolphins | 131 | 14 | 16 | 16 | 9 | 2 | 0 |
| Whatever | 173 | 0 | 5 | 1 | 0 | 0 | 0 |
| Aces | 289 | 11 | 29 | 24 | 21 | 0 | 4 |

The reviewed Whatever tap around 07:57 did not fire on its scheduled window. In that absence game the prior native run linked #42 at 263 one-second samples. Two of 33 raw RF wrist candidates were within half a second of a false link, versus two and three with one-second offsets. No body match or credited play follows from that overlap. There is no named performance estimate for these games.

## Mac costs

The detector sweeps used 62,435 RF and 83,820 DEIM crop evaluations, including repeated frames across windows. Existing RF measurements were reused for the two absence games. No new model or dependency was installed. The log reported Core ML and CPU providers. It does not identify which processor ran each operation.

Reducing the tight-view stage from 39,333 to 5,289 pose calls took 31.52 seconds for November and 33.45 for December, down from 228.16 and 212.34. All retained pose observations were identical. Two derived height estimates differed by under one pixel because the median used fewer frames.

| Added work above saved incumbent | 29 Nov seconds | 6 Dec seconds | Pose calls |
|---|---:|---:|---:|
| Short context across all added views | 156.66 | 160.65 | 22,454 |
| Recheck changed decisions in full context | 191.45 | 234.63 | 30,691 |
| Same recheck after DEIM finished | 174.87 | 215.77 | 30,691 |

The short pass changed two candidate timelines relative to the dense research scan. Reprocessing proposed changes with full surrounding context restored exact results in every window on two fresh runs. Peak Python RSS was 167.8 MB on the final repeat, excluding the Swift worker. These are per-window loop totals with original video decoding, pose and decision logic. They exclude process setup, creation of the previous proposals, full-game inference and output rendering. They do not demonstrate a sub-20-minute app run.

## Verification and next decision

The saved app scoring regression retained 9/9 November and 15/15 December reviewed outcomes and FT/FG classes. The saved runs have 16 predictions each. Unreviewed predictions cannot be classified from the partial reference. The disputed earlier contest at November 31:02.80, December whistle and Spars horn remain unresolved. No minutes, total distance or possession claims changed.

From Baseline35-dev, verify the saved measurements and protected scoring with the following commands.

```bash
d=eval/film-first-refs/next-evidence/impulse-transfer
.venv/bin/python -I -B "$d/verify.py"
.venv/bin/python -I -B eval/film-first-refs/floor-run/events233.py
```

The local experiment plan records the order of hypotheses and tests. The comparison uses observation-only inputs for decisions. Film marks enter the separate scoring step. Keep the measured challenger for research. Next, evaluate a separate, film-first sample of contested tips and catches with nearby rivals before tuning any more thresholds. Require a clear release or retained control by the same player, and score withheld cases alongside false credits. Preserve the current report behaviour until that test improves.
