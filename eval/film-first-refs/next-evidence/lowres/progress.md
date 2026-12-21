# Low-resolution identity research

21 December 2026 · M1 Max · Local research only

## First pass

The 1,056 familiar patches contain 119 readable light #42s, 653 readable alternatives and 284 unknowns. One player can appear repeatedly. The reader trained on the other film's automatic kit links. No reviewed patch labels in training. In the table, each triple gives correct calls, false calls on readable alternatives and calls on unknown patches.

| Method | Native | Compressed 720p at native addresses | Compressed 720p with redetection |
|---|---:|---:|---:|
| Original CNN at .95 | 75 / 35 / 11 | 72 / 32 / 12 | 70 / 36 / 13 |
| Mixed CNN at .95 with temporal median | 79 / 22 / 9 | 78 / 19 / 7 | 78 / 23 / 7 |
| Original digit trees at .80 | 54 / 0 / 0 | 49 / 0 / 0 | 48 / 0 / 1 |

Native detector proposal matching on compressed video retained 77/78 Spars and 41/41 Dolphins reviewed #42 locations. The redetection column matches to the nearest eligible reduced proposal with one-to-one assignment. It excludes unmatched new locations. The 720p controls are x264 derivatives of October footage and the detector used the existing upscaled route. Actual July games have no comparable reviewed crop set.

The mixed temporal reader gained 11 positives without losing any in Spars at fixed 720p addresses. In Dolphins it gained one and lost six. On Aces, where the user was absent, those readers gave 263 and 564 positive patches respectively, including 89 and 391 seconds with at least four nearby positive seconds. These are candidate errors for person attribution. No event credit was assigned. Keep this variant experimental.

Native replay first failed a bitwise check because multiply/divide rounding affected 130 colour values on three Spars patches and 153 on two Dolphins patches. Fixed the height scaling and used the original pinned centres exactly. Both CNN and tree counts reproduce. The first feature import collided with another extract module. It was scoped to this experiment. An early reduced stress run started before the QBC feature cache was complete and was rerun successfully.

Commands from Baseline35-dev, using the private development data and .venv interpreter with -I -B. Use extract.py and features.py with keys sl ql s q rs rq a w j2 j9, then experiment.py, score.py, paired.py, match.py and stress.py a. Run the saved shot replay separately with eval/film-first-refs/floor-run/events233.py. It retained all 24 reviewed outcomes and classes.

## Procedural network adaptation

Completed 384 configurations per source, three time blocks each, then 96 more trials across four new seeds for the top twelve per game. Both selected configuration 156. It updates all layers for twelve epochs with hard-negative loss, training on random valid temporal views at both resolutions. Each finalist is the median of three fresh initialisations. Training with Spars selected the central view, with Dolphins the temporal median. The operating threshold is 0.80.

| Test | Correct #42 | False | Unclear |
|---|---:|---:|---:|
| Native 1080p | 90 | 40 | 13 |
| Fixed-address 720p | 87 | 40 | 15 |
| Redetected 720p | 86 | 34 | 13 |

On reduced October copies, the original link function reproduced all saved rows before changing the reader. Replacing the original number reader with the adapted one gave 21 correct instead of 18 on 42 visible-person checks, four wrong instead of one, and 18 false instead of three across 68 absent/off-camera checks. Requiring the separate digit trees as well gave 14 correct, zero wrong and zero false appearances. The two partial cases are excluded throughout. The Aces absence film gave 1,764 or 326 false linked ticks depending on the training film. Tree agreement suppressed all linked ticks in both directions. This does not establish a true-negative rate in other games.

## Linking and fresh output

The appearance expansion test gave 27/42 direct matches and no wrong or absent calls on the main sample using pre-upscale crops. The fresh reports saw the actual resized input. The initial Dolphins run stopped at 937.66 s on a research module name collision during the contest step. Isolated module names and checked imports. Subsequent full worker runs passed export checks. Using wall time including wrapper imports, the first full Dolphins run took 1,071.10 s and the corrected one 1,034.53 s. Spars took 1,313.28 s. Preparation was reused and training ran concurrently. These are individual measurements, without controlled speed claims.

The raw motion test incorrectly called the Dolphins 41:27 FT miss an FG during a camera pan. A formation-only test would have labelled six native field goals as possible free throws and missed one native FT. The paired-release check found two launches 11.2 seconds apart toward the same stable hoop with nearly identical shooter positions. Fresh paired processing retained the miss and corrected the class. Native controls retained all 24 tested Ruzzty shots. The earlier FT still lacked a resolved outcome. Normal reports unchanged.

The three main position sets and a fourth spaced set together contained 52 visible, 78 absent or off-screen and two excluded checks. Fresh October reports had 33 correct, one wrong, 18 missing and zero false appearances, compared with 19 correct, three wrong, 30 missing and four false appearances. Links during confirmed bench sections fell from 139 to two in Spars and 16 to one in Dolphins. These are 1 Hz ticks. Position references and longer bench intervals overlap. They cannot establish official minutes.

The Runamuk trial improved linked ticks from 472 to 764. No stats available. A separate team-direction replay used relative red and light-shirt positions. It inferred opposite baskets with 63/66 first-half and 43/55 second-half votes in agreement. Two paired shot/rim candidates resurfaced without enough outcome evidence. Strict player-vote conflict handling still prevented a reduced Spars fallback. Dark shirt and blue-shorts rules did not provide comparable evidence.

## Aces hard negatives

The 360 blocked trials gave 74/119 correct, zero false on 653 readable alternatives and zero calls on 284 unclear examples on the native sample. On 720p at fixed locations the corresponding figures were 74/0/0. With actual reduced proposals they were 76/0/0. The latter keeps the 119 original positive addresses as the denominator, treating absent proposals as abstentions. The reader learned from the other positive game and Aces, with one designated absence game reserved for transfer. Standalone hard-negative models still made 2 or 64 patch calls in Whatever. Neither yielded a linked position. The initial expansion method without absence training also yielded zero links on that game, versus 263 saved. This is one absence transfer test.

Using the negative-trained reader as the only trusted check raised the main cached positions to 30/42, with one false appearance and a wrong position on the spaced checks. The initial tree-supported expansion had cleaner results and was retained for fresh trials. The July runs require agreement of both October-trained expansion routes.

## Shot outcome experiments

The Wolves paired trial took 1,544.39 seconds. Linked observations rose from 1,013 to 1,249 but all four shot candidates were uncertain. Both July games then had zero matches on 32 filled stat fields because every value was unknown. No event was added to reconcile a sheet.

A separate RF-DETR pass on 29 frames around each of the six July unresolved attempts found three apparent descending paths. Two had evidence of net passage on Wolves. Only one also had a repeat from the same stance and a second settled lane. The first Runamuk candidate did not show central passage. The second lacked sufficient mesh evidence. Isolated downward paths are inadequate to assign a make.

The first-of-pair rule is a post hoc development experiment. No native resolved call changed in the cached test. On Dolphins the first ball has a clear central trajectory and a sustained net pulse. On Wolves the early release already has passage evidence but the previous fallback left its class unknown. The second Wolves shot remains uncertain.
