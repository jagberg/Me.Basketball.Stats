# Baseline35 · Testing loose-ball rejection

21 December 2026 · M1 Max · Development evidence only

**The new rule reduced loose-ball alerts from 4/5 to 0/5 and preserved every one of the 34 correct recipient matches.** It only withholds a proposal. It cannot award a rebound, identify a player or determine who gained control next. Stay at **8.75/10 for stats and 7/10 for product**. Leave ordinary reports unchanged.

## What improved and where the evidence ends

| Frozen comparison | Prior | New |
|---|---:|---:|
| Original recipient matches | 7/7 | 7/7 |
| Earlier supplementary group | 13/16 | 13/16 |
| Later supplementary group | 14/16 | 14/16 |
| Wrong / unresolved / withheld among 39 | 0 / 5 / 0 | 0 / 4 / 1 |
| Unknown-recipient cases that still drew a proposal | 8/8 | 6/8 |
| Windows with a proposal | 99/227 | 88/227 |
| Distinct proposals after duplicate checks | 93 | 82 |
| Near a reviewed hold | 14/78 | 14/78 |
| Near a loose contact | 4/5 | 0/5 |
| Near an uncertain contact | 2/8 | 1/8 |

The two comparisons answer different questions. Recipient matching uses the existing 23-pixel head threshold, six-pixel lead over a competing marked body and 0.16-second timing tolerance. The 96 reach examples check timing only, from three frames before through ten after the reviewed reach. Five unsuitable examples were excluded from the hold and loose counts. On the 64 examples over seven seconds away from the recipient references, hold overlap stayed at 6/51 and loose overlap fell from 3/4 to 0/4. The examples influenced this development work. They are not independent validation.

Exact two-sided 95% binomial intervals are 72.6–95.7% for 34/39 and 0–52.2% for 0/5. Selection and tuning add uncertainty beyond those intervals. Six unknown recipients still draw proposals, and no current measurement establishes a full-game false-credit rate.

## What changed

For a candidate supported by at most two direct head samples, inspect the following 0.8 seconds. A ball that stays high and travels away, exits sideways quickly or continues falling well beyond the initial reach can invalidate a catch. Require continued observations for a fall. A ball disappearing near a chest is insufficient. A separate test checks for a short rise, a measured apex away from the head, then a smooth descent. A pass can also create this shape, so the only action is to withhold.

The early fall rule alone removed two good catches. Requiring a visible continuation restored them. It left one alert at December 05:57.72. The arc rule was developed after inspecting that case. It removed that alert at 16, 18 and 20 frames. The original and horizontally flipped measurements supported it, while the DEIM arc check alone did not. The earlier November 28:27.36 proposal was withdrawn. The later 28:29.08 match survived, along with all three December #35 matches.

| Game | Withdrawn proposal onsets, video time |
|---|---|
| 29 Nov | 13:39.76, 28:27.36, 42:19.28 |
| 6 Dec | 04:55.96, 05:54.60, 05:57.72, 09:32.84, 10:34.12, 16:29.44, 26:31.40, 34:48.72 |

These 11 withdrawals include four reviewed loose contacts. The rest cannot be counted as seven more corrections.

## Attempts to disprove the result

* Background motion could be estimated throughout 97 of 99 windows. All nine initial withdrawals survived correction. The combined arc rule also made the same decisions after correction.
* Shifting only ball evidence through all 49 integer offsets from −24 to +24 frames achieved 34 matches, 14 hold overlaps and zero loose alerts at offsets −6, 0 and +1. A one-frame advance restored one alert. Reversing time lost two correct recipients.
* Dropping every fifth selected point brought one loose alert back in one of five phases. Removing a pair of consecutive points kept all loose alerts out for only 4/20 placements. Testing whether the endpoints agreed with local velocity improved that to 14/20. All 34 recipient matches stayed intact.
* For missing selections with intact video, rerunning RF-DETR and accepting only directly measured centres consistent with the surrounding path preserved the result for 20/20 placements. This cannot recover genuinely missing video. Without artificial gaps the extra pass changed **zero** decisions, so avoid paying for it by default.
* On 400 visible ball marks, the selected path matched 348 within 12 pixels with two wrong. Frame-local wide RF matched 314 with 12 wrong. Flipped RF matched 303 with two wrong. Guarded additions from flipped RF reached 350 with two wrong. The two additional points alone do not justify another full sweep.

## Ruzzty transfer

The comparison below counts the same head track and onset after a second inference pass. Require two shared observations, mean head separation at most 12 pixels and onsets within four frames. The pose comparison also changes crop layout. No named player credit is inferred. The shifted controls move the reflected ball by eight frames in each direction.

| Game | Windows | Original wrist candidates | Agree after changing ball only | Poses only | Both | Early / late |
|---|---:|---:|---:|---:|---:|---:|
| Whatever | 173 | 33 | 25 | 24 | 18 | 2 / 1 |
| Aces | 289 | 108 | 70 | 73 | 54 | 11 / 4 |
| Spars | 217 | 75 | 61 | 36 | 30 | 5 / 0 |
| Dolphins | 131 | 56 | 46 | 30 | 29 | 1 / 1 |
| Total | 810 | 272 | 202 | 163 | 131 | 19 / 6 |

The 131/272 agreements measure repeatability, not accuracy. The largest loss from changing poses occurred on Spars. Whatever and Aces use rim cues, while Spars and Dolphins use a different player-centred schedule. The absence games give no proof of a player's identity from timing alone.

## Runtime and reproducibility

The diagnostic pass processed 83,820 scheduled frame crops across 1,037 windows. Repeated source frames count more than once. With a fresh RF session the ordinary fallback used 171 November calls in 11.71 seconds and 123 December calls in 7.57 seconds. Session setup took 57.05 seconds. Replaying the union of deliberate gap requests took a further 34.59 and 31.25 seconds. These measurements exclude the app's original detection, reporting and export work.

A separate fresh repeat of the adaptive pose and ball checks took 469.73 seconds combined across the two games. It reproduced all 227 window decisions exactly using earlier automatic inputs. The saved scoring replay was unchanged at 9/9 November and 15/15 December shot outcomes and classes. This is not a new full-game runtime.

From the local Baseline35-dev workspace, check the saved results with the following commands. The Git snapshot excludes the required footage, model weights, reference labels and numeric caches.

```bash
d=eval/film-first-refs/next-evidence/release-test
.venv/bin/python -I -B "$d/verify.py"
.venv/bin/python -I -B eval/film-first-refs/floor-run/events233.py
```

Next, test the frozen rule on independently selected tips, catches and immediate passes before adjusting it again. The strongest current limitation is the small, development-influenced negative set. Keep the sealed holdout untouched and retain unknown ownership, minutes and distance where unsupported.
