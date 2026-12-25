# Me.Basketball.Stats

Baseline35 analyses basketball video locally on Apple Silicon. This branch contains research snapshots. The full Mac app, private caches, weights and footage are separate. Replay commands require the matching local development checkout.

## Model findings and decisions

The [720p Ruzzty study](eval/film-first-refs/next-evidence/lowres/results.md) improved #42 position matches from 19/52 to 33/52 and reviewed shot matches from 1/24 to 5/24 on two compressed October controls. An isolated Spars run took 19:32 on prepared input. The July reports matched none of 32 populated workbook fields, with 29 unknown and three undercounts. The changes remain experimental.

The [six local challengers](eval/film-first-refs/next-evidence/six-models/results.md) produced no improvement in 227 first-control decisions. The existing ball path matched 348/400 marked centres. The [cross-game jersey trial](eval/film-first-refs/next-evidence/number-transfer/results.md) reduced readable false #42 calls from 35 to zero at an exploratory threshold, while correct calls fell from 75 to 54 of 119. Neither experiment changed normal reports.

- [ADR 0001 — Keep temporal ball selection](docs/adr/0001-ball-selection.md)
- [ADR 0002 — Separate jersey training from attribution](docs/adr/0002-jersey-training.md)

The saved four-game development rubric remains 8.75/10 for stats and 7/10 for the product. The protected replay matched all 24 reviewed Maccabi shot outcomes and FT/FG classes. Full-game recall and independent accuracy remain unknown.

That 8.75 holds only on the exact frames the rules were written on. In the [frame-shift test](eval/film-first-refs/frame-shift/results.md), starting the same four films two frames later cut matches from 80 to 49 of 81 and the score to 3.75, although every source pixel was unchanged. A control that realigned the Ruzzty sampling recovered all 36 plays in two games. [Replays of the first shot look](eval/film-first-refs/frame-shift/first-look/results.md) suggest it needs more pictures, not looser rules.

## Opt-in entries

- [Player check](eval/film-first-refs/presence/results.md). Reports "not confirmed" with every stat null when #42 is not found. Its cutoff is supported by development games only. It follows a [game the player missed](eval/film-first-refs/unseen-absence/results.md), where the build credited nothing but tracked a team-mate.
- [Tolerant intake](eval/film-first-refs/intake/results.md). Accepts a 1080p Ruzzty film with up to two stray camera frames.

- [Dead-ball check](eval/film-first-refs/dead-ball/results.md). An optional step after the report asks whether the ball was already dead before each credited field goal. It needs a person or a cloud model to read stills; the app itself stays offline.

With that check the unchanged scorer gives 9.00 instead of 8.75 on the four development films. The gain is one play, chosen knowing the answer, and two possible missed threes are not in the references; if both are real the figure is 8.00. On films shifted by a few frames the app alone scores 2.75 to 4.25, and the best version with cloud help 6.25. [Trials and failures](eval/film-first-refs/watch-clip/).

The one test on an unseen game failed. On [22 November](eval/film-first-refs/unseen-22nov/results.md) the locked version crashed. With the crash fixed it finished but followed the opposing team, for at most 3.0 of 10. The [crash fix](eval/film-first-refs/empty-throws/) is now in the normal Maccabi command; the team choice is not fixed. The 9.00 therefore has no support outside the four development films.

- [Stat confidence, trial](eval/film-first-refs/confidence/results.md). Compares runs started a frame apart and lists clips worth a second look. The version fixed beforehand missed its marks; three extra runs look promising but are unproven.
- [Gemini Helium on video, trial](eval/film-first-refs/helium-video/results.md). Found 9 of 10 checked plays with two false ones, which missed the mark.

A few one-off scripts and hash lists that hold local paths are not published. Run logs, films and caches named in these notes stay local.
