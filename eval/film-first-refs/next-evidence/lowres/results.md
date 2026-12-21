# Baseline35 · Ruzzty #42 at 720p

**21–22 December 2026 · six-hour local development session · M1 Max, 32 GB**

The number reader and linking changes improved the two October resolution controls. The July games still failed the full-game workbook comparison. Retain the work as opt-in research. The physical development grade stays **8.75/10**. The conditional 9.00 in the older projected scoring view depends on a disputed rebound. It cannot justify opening the sealed November holdout. No change to normal reports or the prior product grade.

## What was measured

Both October tests used compressed copies of familiar games. July started at 720p. The full research worker uses locally prepared 1920×1080 inputs for the existing detector. Resizing creates no new detail. Model fitting and source preparation are outside the timed reports. One source game trained the reader used for the other October game. July required both readers to agree. No workbook counts or film labels entered the inference route. The October examples influenced design choices, so the results are development measurements.

### Reviewed shots

| Resolution control | Saved matches | Experimental matches | Reviewed negatives credited |
|---|---:|---:|---:|
| Spars | 1/12 | 3/12 | 0/26 |
| Dolphins | 0/12 | 2/12 | 0/19 |
| Total | 1/24 | **5/24** | **0/45** |

All five resolved calls matched class and outcome. Nineteen reviewed shots still lacked a correct answer. Exact two-sided 95% binomial intervals give 7.1–42.2% for 5/24 recall and 47.8–100% for 5/5 reviewed precision. Zero calls on 45 reviewed negatives has an upper bound of 7.9%. Repeated observations within games and evaluation-informed decisions make these descriptive intervals. The existing saved Maccabi 9+15 and native Ruzzty 12+12 checks passed separately, including the original classes and outcomes. The Maccabi check covers a subset of predictions. This session did not rerun those full games.

### Position at 1 Hz

Four review sets give 66 checks in each game. The tolerance is 45 pixels in the 1280×720 scoring space. These are directly linked observations, with no interpolation added by this comparison.

| October control | Correct while visible | Wrong body or location | Missing | False while absent or off screen | Linked ticks in reviewed bench sections | All linked ticks |
|---|---:|---:|---:|---:|---:|---:|
| Spars saved | 16/28 | 1 | 11 | 4/38 | 139 | 995 |
| Spars experimental | 17/28 | 0 | 11 | 0/38 | 2 | 992 |
| Dolphins saved | 3/24 | 2 | 19 | 0/40 | 16 | 277 |
| Dolphins experimental | 16/24 | 1 | 7 | 0/40 | 1 | 1,028 |

Two Dolphins cases excluded. Combined visible matches rose from 19/52 to 33/52. The expanded route returned a position for 34/52 visible checks and left 18 unanswered. One returned position was wrong. The 78 absent checks overlap the longer bench review, which still contains three false linked seconds. A 45 px match can include a neighbour. Linked time cannot establish minutes, speed or distance.

### What improved identity

1. Compare a central patch with four neighbours aligned by forward and reverse optical flow. Patches failing kit or alignment checks cannot add a vote. At reviewed native locations 118/119 target proposals still had a corresponding detection on the reduced copies.
2. Adapt a procedural digit reader to weak, automatically linked examples. Use held-out minute blocks and a two-second separation within the source game. The search covered 384 configurations per source, 96 further seed trials in total and 360 hard-negative trials. The final reader takes a median across three initialisations.
3. Require the separate digit trees to corroborate number anchors. Expand those anchors by appearance learned from different time blocks of the same recording, with a margin against rivals and a unique body at each tick. Require repeated evidence before extending a presence interval.

| Reader on redetected October addresses | Readable #42 calls / 119 | Wrong / 653 other readable | Calls on 284 unclear patches |
|---|---:|---:|---:|
| Original CNN | 70 | 36 | 13 |
| Mixed-resolution temporal CNN | 78 | 23 | 7 |
| Adapted network alone | 86 | 34 | 13 |
| Adapted with Aces absence negatives | 76 | 0 | 0 |

These 1,056 familiar patches are enriched for particular players, with repeated appearances. Unmatched target addresses count as misses. The evaluation cannot measure all false proposals in an entire recording. The cleanest patch reader failed to give the safest downstream links. Using it as corroboration gained three matches in cached main checks but introduced an absent-player call and a wrong spaced position. The full trials used tree-supported appearance expansion.

On the separate Whatever absence game, a cached replay reduced the old 263 linked ticks to zero. A fresh transfer run saw 21,037 number crops and kept zero seeds. The research guard raised `Insufficient number evidence` after 581.60 s, before links or a report. This blocked player credit. It also means the worker cannot yet finish gracefully for a game with no usable target. No true-negative rate follows from a single game.

## Where the shots went

In the paired October replays, 20/24 reviewed shots had a link within one second that coincided with a native linked body within tolerance. This comparison uses native predictions as a diagnostic. Just 12/24 had an upward-flight proposal within 1.5 s and 13/24 had a rim nomination within 0.8 s of the native rim time. Only six had both. The groups overlap and are not sequential filters.

The release-led search found a repeatable basket for 37/44 automatic lifts across the four games. It saw six downward crossings. One crossed in front of the basket on a reviewed miss. A flight passing through the image of the hoop is insufficient evidence of a make.

- **Spars** had conflicting basket votes. A new fallback requires three different existing rim windows on one side of a detected break, all agreeing with a resolved anchor. It checks target linkage and upward movement. In cached replay it recovered foreground misses at 29:15.6 and 42:28.6. The 30:06.4 candidate stayed unresolved. The fallback changed no fusion events in the other three reduced games or the two native runs.
- **Dolphins** had a camera pan during a free throw. Repeated stance, basket location and two separate flights corrected the second release at 41:27.0 from a field-goal miss to a free-throw miss. A first-release check used ball observations and net movement to recover the probable make at 41:15.8. A direct nearby number read supported the first release.
- **Runamuk** had no credited shot. A later camera-motion test registered small hoop boxes across adjacent views. It found similar formations, nearby jersey reads and crossings for 12:24.8 and 12:34.8. Both lacked a post-exit motion signal. Keep them as uncredited candidate attempts with unknown outcomes.
- **Wolves** had one probable free-throw make at 37:55.2. The crop pass saw frames 56910, 56912, 56915 and 56924. The separate direct-number test found no corroborating read near this stance. Motion and repeated body links supplied the identity evidence. The nearby-number test itself misses moving players and cannot disprove identity. The separate release-led pass also missed the crossing with its alternative time anchor. Treat the call as unverified.

The Runamuk report left all 16 populated reference fields unknown. Wolves left 13 unknown. The three returned fields were short of the full-game reference by ten points, two made free throws and three attempted free throws. **Zero of 32 populated fields matched**, with 29 unknown and three disagreements. Partial totals cannot validate a particular play or prove it wrong. No missing counts were filled from the sheet.

## Anonymous basket outcomes

These are rim-window tests at the same 220 automatic October locations, of which 63 have known outcomes. A positive here means a make signal for any player. It is separate from who shot. In the first two rows, correct calls include makes and misses.

| Existing mesh decision | Correct | Wrong | Unknown |
|---|---:|---:|---:|
| Native 1080p | 35 | 0 | 28 |
| Reduced 720p | 24 | 1 | 38 |

The reduced error was a false passage in Dolphins at 51:04.4. A tightly cropped detector searched 29 frames per window. The following columns count made-basket signals. Uncalled windows can contain misses or abstentions.

| Rule | Reduced makes found / 21 | Reduced false makes / 42 | Native makes found / 21 | Native false makes / 42 |
|---|---:|---:|---:|---:|
| Existing decision | 11 | 1 | 13 | 0 |
| Existing make plus required crossing | 8 | 0 | 9 | 0 |
| Required crossing and either a make or post-exit motion | 10 | 0 | 10 | 0 |
| Keep prior decisions and add post-exit evidence only on unknowns | 13 | 1 | 14 | 0 |

The additive rule keeps the old false positive. Its two additional reduced makes were Spars 50:37.4 and Dolphins 28:37.2. Only the latter was additional on the native stream at the nominal offset. Moving the measurement two frames early or late gave 1–2 new reviewed makes and zero added reviewed false makes per resolution. At the nominal offset **two additional unreviewed calls per resolution** have unknown accuracy. The sample is small, repeatedly examined and shared between resolutions. The worker used the CPU model for the reduced sweep and a Core ML enabled session for native, so the difference cannot be attributed solely to resolution.

A strict crossing alone gave 14/21 makes and 9/42 false positives on the reduced copies. Ball deceleration or lateral speed reduction added three correct calls alongside five false ones on unresolved windows. Requiring sustained net movement with a crossing found only four makes. The more useful cue was excess brightness change in the aligned net after the ball cleared, relative to both flanks and to the previous background. It remained an offline diagnostic. None of these net scores feed the full reports.

## Reproduction and limitations

From Baseline35-dev, with the saved local inputs, caches and weights intact, use the following checks. They read existing completed reports. The outcome and export scorers regenerate only local evaluation summaries.

```bash
d=eval/film-first-refs
h=$d/next-evidence/lowres
.venv/bin/python -I -B "$d/floor-run/events233.py"
.venv/bin/python -I -B "$h/check_pair.py"
.venv/bin/python -I -B "$h/outcomes.py"
.venv/bin/python -I -B "$h/exports.py"
.venv/bin/python -I -B "$h/losses.py" paired
.venv/bin/python -I -B "$h/crop_score.py"
.venv/bin/python -I -B "$h/dynamics.py"
.venv/bin/python -I -B "$h/check_residual.py"
.venv/bin/python -I -B "$h/exit_score.py" low native
.venv/bin/python -I -B "$h/verify.py"
```

For a fresh experiment use `.venv/bin/python -I -B -u "$h/fresh.py" "$prepared_film" "$fold" --consensus` with the prepared 1080p25 research copy. Use fold 1 for Spars, 0 for Dolphins, and both for July. The earlier paired and recovery modes isolate the two release tests. The existing app launcher does not enable these experiments. Model arrays, references, caches and footage stay local.

An initial Dolphins run stopped after 937.66 seconds on a module collision. A later Wolves startup failed on another import collision. The isolated worker passed the import smoke test and subsequent runs completed. An older paired Spars shell exited with a parse error after the worker had written and verified its exports. Its saved analysis and linked positions matched the prior Spars trial exactly. The current shell passed syntax checks. Timing includes interpreter startup but excludes the earlier preparation, training and separate experimental sweeps. Worker RSS is a process peak, not whole-system memory pressure. Core ML partition warnings allow CPU fallback. Device use per operation is unknown.

## Full worker measurements

These are successive variants of the experimental route. The lighter-load run was launched after the other research workers exited. Other timings overlap local training, crop extraction or a second game. The timing differences cannot establish a speedup from any single change.

| Game and configuration | Wall including startup | Worker seconds | Peak worker RSS, decimal MB | Linked ticks | Probable / uncertain events |
|---|---:|---:|---:|---:|---:|
| Runamuk, paired class | 19:53.76 | 1,190.17 | 2,380 | 764 | 0 / 0 |
| Wolves, paired class | 25:44.39 | 1,540.64 | 3,290 | 1,249 | 0 / 4 |
| Wolves, recovery | 30:00.40 | 1,795.75 | 3,145 | 1,249 | 1 / 3 |
| Dolphins, paired class | 17:14.53 | 1,031.44 | 2,997 | 1,028 | 1 / 2 |
| Dolphins, recovery | 28:29.54 | 1,704.55 | 2,205 | 1,028 | 2 / 2 |
| Spars, paired class | 25:46.21 | 1,542.20 | 2,567 | 992 | 1 / 2 |
| Spars, basket consensus | 33:10.94 | 1,986.51 | 2,148 | 992 | 3 / 2 |
| Spars, same build alone | **19:32.13** | 1,168.92 | 3,085 | 992 | 3 / 2 |

For isolated Spars, proxy decode took 145.66 s, base detection 133.77 s, identity 154.12 s, dense detection 199.89 s, ball windows 113.71 s, paired crops 151.64 s and hand contact 142.77 s. Some stages overlap. In a separate 5,000-frame probe the decoder took 19.45 s with three threads and 10.39 s with ten. Sampled pixel hashes agreed. The full paired Spars worker used ten threads and matched all links and analysis from the three-thread trial. Only the isolated consensus timing tests that build without competing research jobs. It clears twenty minutes by 27.87 seconds before source preparation.

### Locations on this Mac

Each final folder below contains `baseline-benchmark.json`, `analysis.json`, `index.html`, `plays.csv` and `court.mp4`. All four replays and the three available `highlights.mp4` files decoded to completion with FFmpeg. Runamuk had no credited events and no highlights. The two consensus Spars runs gave identical SHA-256 digests for the HTML, analysis, CSV, player links and both MP4s. File checks do not establish tracking accuracy or browser synchronisation.

Base directory is `~/Movies/GloryLeague/Development/ruzzty/`.

| Game | Local folder |
|---|---|
| Spars isolated | `research-20261221T175628Z-0e84d44e32` |
| Spars concurrent | `research-20261221T172308Z-43d2f26ac7` |
| Dolphins | `research-20261221T172413Z-09b26b449a` |
| Runamuk | `research-20261221T160250Z-b5f5783ecd` |
| Wolves | `research-20261221T165412Z-f908318cfa` |

## Stress tests and play-level changes

### Position checks that changed

| Control | Newly correct | Previously correct, now missing | Other changes |
|---|---|---|---|
| Spars | 08:42, 29:02, 29:10, 31:07, 37:40, 42:07 | 34:05, 34:07, 34:24, 34:30, 43:29 | Removed false appearances at 03:37, 04:55, 07:01, 22:52 |
| Dolphins | 08:24, 08:42, 09:14, 09:38, 11:18, 12:07, 13:14, 18:44, 18:52, 19:02, 19:47, 21:15, 36:21 | None | 13:47 wrong to missing. 15:35 missing to wrong by 496.7 px |

On seconds where all three versions returned a position, agreement within 45 px of the native prediction rose from 673 to 715 of 719 in Spars and from 201 to 222 of 223 in Dolphins. This tests consistency. A native prediction can also be wrong.

A cached guard rejected weak jumps at the boundary of a track after compensating for camera motion. At Dolphins 15:35 the 399 px jump remained about 399 px after compensation in 960-wide proxy coordinates. The guard removed it, leaving 33 correct, zero wrong and 19 missing on the two reduced games. Two apparent jumps in Wolves were retained after camera compensation. Testing the older saved streams also flagged an unverified Wolves position at 07:52. No full report was rebuilt with this post hoc rule. A separate fallback requiring two alternative readers to agree added three Spars ticks, including a bench error, without gaining a reviewed match. Reject it.

### Fragility of the scoring gains

Four Spars releases supported a common basket. Dropping the resolved anchor at 37:19.8 removed the fallback. Raising the required link strength from 0.70 to 0.75 had the same effect. This is a material dependency on one play. For Dolphins and Wolves, the two first-release crop tests returned exactly the same crossing frames for each shift from −2 to +2 frames in both CPU-only and Core ML enabled sessions. Fixed crop timing robustness does not remove the uncertainty about anchor selection or player identity.

All six highlight segments included their declared event. Each probable event appeared exactly once. On 1,200 decoded frames, the mean absolute error between grayscale interior thumbnails and the source was lowest at zero shift in each segment, tested over ±5 frames. This checks local alignment against the prepared source. It does not verify whether the basketball decision was correct.

Additional checks in this folder are `consistency.py`, `check_endpoint.py`, `pan_endpoint.py`, `gaps.py`, `stability.py` and `check_reel.py`. The stability test repeats detector inference. The other checks reuse local evidence or decode short stretches. The plan and interim observations are retained beside this report.

### Decision

Keep the experimental route separate. The largest measured remaining loss is getting from a visible shooter to a nominated, attributable ball flight. Prioritise recovering those missing flights while retaining the negative checks. Test the weak endpoint guard and post-exit motion on a separate sample before considering deployment. Do not loosen the basket rule to match the workbook. Possession, official minutes, distance and a complete box score remain unverified.

### Local reproducibility

The local-only manifest `frozen.sha256.log` pins 111 files, including both model bundles, research scripts, the four prepared sources and the selected exports. Verify from Baseline35-dev with `shasum -a 256 -c eval/film-first-refs/next-evidence/lowres/frozen.sha256.log`. This records the session for reproduction. The build remains experimental and is not frozen for holdout evaluation.
