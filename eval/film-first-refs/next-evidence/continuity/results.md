# Baseline35 · First control under occlusion

21 December 2026, M1 Max. Development work only. The four-game stats score stays **8.75/10** and the product checklist stays **7/10**. There is no new automatic player credit. No sealed game was used.

## What changed

The new comparison follows each head, shoulder pair and hip pair in both time directions. It accepts a link only if the two directions group the observations together. A candidate must survive direct-only, full and alternate-frame estimates and have repeated wrist proximity without another tracked hand in the contest. A separate wrist test looks for the same hand moving with the ball on multiple observed frames in two crop layouts. A later catch cannot replace a prior one unless the two onsets are within four frames and their tracks overlap for at least two pictures. The method starts from the earlier role-box proposal and leaves that proposal intact when the extra tests have no evidence. It can therefore retain old errors.

### Who first controlled the ball?

The frozen test requires a mean head error within 23 px on at least two comparable samples, at least a 6 px margin over the nearest rival and onset within 0.16 seconds of the film interval. Each row is a selected development sample. Only the judge receives film labels. “Wrong” means the proposal identifies a different marked person. “Unresolved” means it cannot be linked confidently to a marked person. “Withheld” means no proposal.

| Judgeable cases | Original matches | Previous sparse fallback | New matches | Wrong | Unresolved | Withheld |
|---|---:|---:|---:|---:|---:|---:|
| Original seven | 4/7 | 5/7 | 6/7 | 0 | 0 | 1 |
| Earlier 20, 16 judgeable | 11/16 | 11/16 | 11/16 | 1 | 4 | 0 |
| Subsequent 20, 16 judgeable | 11/16 | 11/16 | 13/16 | 1 | 2 | 0 |

All eight unjudgeable cases in the two supplementary sets still have an anonymous proposal. They should stay uncredited. Those two sets were drawn from existing proposals and cannot evaluate the recall of automatic window selection. The marks predate this round but these cases have influenced the research. There is no clean generalisation estimate.

| Video and proposed onset | Earlier verdict | Why the score changed | Direct evidence |
|---|---|---|---|
| November 07:31.36 | Withheld | Bidirectional track matches the marked recipient | 4 direct pose and ball samples |
| December 08:34.96 | Unresolved | The new head track clears the original separation test | 6 direct pose and ball samples |
| December 27:46.36 | Wrong player | The later, overlapping candidate matches the marked person | 4 direct pose and ball samples |
| December 35:45.16 | Unresolved | Two crop layouts support the same wrist trajectory | 6 close direct samples |

These are anonymous body-and-time matches. A matched teammate is not a personal rebound. All three December target matches held throughout the stress tests. The November 28:28.96 putback sequence still lacks the earlier first-control decision. At 31:02.80, a later pickup by #35 cannot establish that a prior opponent failed to control the ball. The new short hand test provided no resolution there.

### Attempts to disprove the gains

* All 227 windows produced 88 original, 101 previous sparse and 96 new proposals. Of 20 changed proposals, eight are additions. Five near-duplicate onset pairs remained within 12 frames. Never turn these counts into box-score totals.
* All four gains survived moving poses three pixels left or right, exchanging left and right wrist names and suppressing the weaker wrist. None appeared with an eight-frame time shift or a 60 px horizontal shift. A displaced control could still lose an existing match.
* Removing one in five pictures across five phases gave 4–6 of seven and 12–13 of the later 16. Removing the first two pictures at the baseline onset left 5/7. Before the timing safeguard a later catch displaced December 44:47.20. The safeguard retained that match.
* A stricter veto for unlinked rival wrists lost one improvement. A two-layout majority removed the correction of a wrong player. A direct trajectory without the earlier proposal lost December 04:11.04. These failures rule out unconditional replacement.
* Among 96 separate contact examples, the guarded split method landed near 13/78 holds and 4/5 loose touches. On the 64 outside a seven-second neighbourhood of the older controls it landed near 6/51 holds versus 3/51 before and still fired near 3/4 loose touches. Counting only sustained wrist proximity on the long path instead found 21/78 holds and 0/5 loose touches, but often picked a later controller. The timing test does not establish ownership. These samples overlap other development work.

## Runtime and checks

The 227-window split measurement took 258.61 s for November and 228.48 s for December. The wide view initially stopped because a valid window contained no poses. The script now records the empty measurement and resumes. The centre view took 135.45 s and 123.17 s. These extra costs alone disqualify the full research sweep for everyday use. Timings exclude downstream scoring. The app did not change. The saved four-game event audit again matched 9/9 and 15/15 protected Maccabi outcomes and FT/FG types. There were 16 predicted attempts in each game, so these partial-reference matches do not establish exact list equality or full-game precision.

### Can the extra measurements be restricted?

All times in seconds on the Mac. Both fresh rereads ran alongside the 1080p search. They use saved automatic inputs, decode the requested original frames again and compare every exported proposal with masked-cache replay. The wall column includes the local decode and solve loop. Whole process time also includes startup, Python imports, loading earlier observations and the Swift helper build.

| Measurement | November calls | November wall | December calls | December wall | Both games, whole process |
|---|---:|---:|---:|---:|---:|
| Four-frame margins | 4,866 | 73.33 | 4,652 | 73.83 | 151.16 |
| Two-frame margins, skip distant tiles | 3,467 | 55.92 | 3,336 | 53.73 | 113.46 |

Both reproduced the corresponding masked comparison exactly. The full offline sweep made 82,628 pose calls. The four-frame schedule changed only the height estimate in 11 proposals and shifted one December onset by 0.12 seconds. The smaller schedule preserved its timing and head positions and changed height in another 13 proposals. No reviewed first-controller result changed. Eliminating the temporal margin lost a correct person and reinstated a wrong person. The smaller schedule is a candidate for further research. No full-game latency claim follows from this additional stage.

## Ruzzty recordings

These are candidate windows, not possessions. A sequence can appear twice. Ball frames count windows with at least one ball per frame and count the same source frame again if windows overlap. Use these totals to compare the two identically scheduled views only. No roster, named output, game result or box-score total enters the extractor.

| 1080p game and crop | Windows | Ball frames | Near hoop | ≥6 linked observations | ≥25 linked observations |
|---|---:|---:|---:|---:|---:|
| Whatever, rim centred | 173 | 4,074 | 48 | 35 | 11 |
| Whatever, lower | 173 | 4,568 | 49 | 28 | 10 |
| Aces, rim centred | 289 | 13,239 | 207 | 169 | 93 |
| Aces, lower | 289 | 15,327 | 215 | 176 | 112 |

The two 520 px crops use the same horizontal centre. The second moves down by up to 140 pixels, clamped to the image. Each covers 91 pictures. Ball frame totals include background and nearby balls. For paths the algorithm requires a single ball near a measured hoop, then links plausible continuous observations. Neither a large number of frames nor a long path proves identity or control.

The first Whatever pass produced 4/8 hints on nearest reviewed shot sequences. With a check on the net and off-centre departures, it reached 6/8. Following the later descent and lateral exit at 05:42 yielded 7/8. Reusing all 105 previously scheduled detector retries yielded 8/8 for either view, matching the prior broader search. The 03:22 pass stayed unknown. The 03:26 retry found a rim deflection consistent with the corrected 03:27 miss. All four other non-shot sequences stayed unknown. The shooting foul and official attempt eligibility remain separate. No attempt was assigned. These development sequences informed the changes.

On the saved October proxy crops, three raw passage hints disagreed with Spars. Requiring net evidence removed all three. With the added reversal test the net-supported variants matched 6/12 Spars and 10/12 Dolphins outcomes and withheld the rest. The original comparison here is the localized historical list, not a full-game recall test. On Aces the lateral exit detector also triggered on 7 reversed trajectories in the original view and 6 in the lower view. Reject automatic miss credit.

### Stress tests on apparent control

On Whatever the two ball crops agreed on two sustained hand candidates. Both survived at least one alternating-frame schedule. Offsetting the ball eight frames earlier or later yielded one agreement in either direction. Suppressing a candidate if the same body remained plausible under a shifted ball kept one original candidate and no shifted one. There is no film-confirmed positive in this subset from which to estimate recall.

On Aces the two layouts each proposed sustained wrist co-motion in 38 and 46 windows. Both proposed in 34, with 32 agreeing on time and body. The same test on an eight-frame early or late ball gave 5 and 10 agreements. Requiring support in at least one alternate-frame sample reduced the 32 to 21. Rejecting ambiguous time and position shifts reduced that to 15, with 5 and 4 agreements still occurring on the early and late controls. Those are deliberately corrupted data, not measured false-positive rates. The surviving detections remain unverified.

The Whatever 07:57 tip illustrates the problem. Both crops found just three qualifying wrist observations at 07:57.48–07:57.56, with apparent exit speeds 220 and 233 px/s in 720p coordinates. The same hand track also appeared to qualify when the ball was shifted eight frames early or late. This cannot confirm #77, a deflection, or #9’s subsequent control. Aces had 16 two-crop agreements on brief contacts, with 13 early and 11 late. A proximity-only tip rule fails this test.

### Transfer to October player-centred windows

The final check used independent automatic schedules from the existing October #42 experiments. These are selected player-centred windows, so their raw counts cannot be compared to the rim-centred November tests as accuracy. Each count below is a window with a candidate. An eight-frame shift is 0.32 seconds.

| Recording | Windows | Sustained carries | After sampling and ambiguity checks | Eight frames early after checks | Eight frames late after checks |
|---|---:|---:|---:|---:|---:|
| Spars | 217 | 87 | 52 | 13 | 4 |
| Dolphins | 131 | 50 | 29 | 9 | 2 |

A movement that appears to follow a hand can arise when two people already stand in the likely ball path. These counts cannot justify crediting a touch, rebound, turnover or assist. The next useful test is a genuinely separate set of controls with a clearly visible release, hand change and subsequent possession. Require a measured change in trajectory that coincides with the receiving hand, and test exact player selection with close opponents still in view. Avoid more threshold tuning on the same seven catches.

## Reproduction

From Baseline35-dev, run the following to recheck the saved results without opening film.

```bash
d=eval/film-first-refs/next-evidence/continuity
.venv/bin/python -I -B "$d/check_all.py"
.venv/bin/python -I -B eval/film-first-refs/next-evidence/roles/verify.py
```

The first check verifies comparisons and cache structure. The second verifies the older frozen baseline. Full measurements are in the same local experiment directory, including plan.md, perturb.score.json, pair.score.json, tiles.score.json, compact-time.json, retry-score.json, the four contact and shift summaries, and verification.log. The compact stage can be repeated from video with `.venv/bin/python -I -B "$d/bounded.py" --tiles`. The RF and pose stages are exploratory offline sweeps and exceed the normal runtime budget. Do not use these scripts as the watched-folder pipeline.

The round started at 09:55:41 Sydney time and passed final dataset verification at 12:02:31 on 21 December. It covered 227 Maccabi windows and 810 Ruzzty windows. All timestamps identify development recordings. The scoring and holdout rules are unchanged. Film, intermediate detections and code stayed on the Mac.
