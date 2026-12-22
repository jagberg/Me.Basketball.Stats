# Exp-242 · Confirm the player is there before following anyone · result

22 December 2026, Claude Code. [Plan, frozen first](plan.md) · [Input change](addendum.md) · [Input hashes](inputs.sha256) · Output hashes: [23 July](unseen-jul23.sha256), [6 August](unseen-aug06.sha256)

**Pass on the written rule, but the unseen games did not stress the cutoff.** Both finished cleanly and credited nothing. In both, the pinned link step linked nobody, so the share was 0 of 0. The 0.5 cutoff is supported by development games only.

| Run | Played | Linked seconds | Share in long stretches | Outcome | Wall time |
|---|---|---:|---:|---|---:|
| 8 October v Spars, development | yes | 1,405 | 0.985 | same analysis, CSV, page, court and highlight files as `run163-S`, byte for byte | 22:41.89, two jobs at once |
| 19 November v Whatever, development | no | 263 | 0.114 | not confirmed, exit 0; crashed on 19 December | 6:56.54, two jobs at once |
| 6 August v Drunken State, unseen | no | 0 | 0 | not confirmed, exit 0, every stat null | 6:54.72 |
| 23 July v Spars, unseen | no | 0 | 0 | not confirmed, exit 0, every stat null | 5:09.78 |

What the unseen runs do show: the clean finish works. The pinned route would schedule zero dense frames for both films, and its detector raises `Invalid schedule` on an empty list, so it would have stopped without a report. That is from replaying the scheduler and reading the code; the old route was not run on them.

## Failure on the way

The launcher first refused 23 July before decoding because the camera wrote two late packets with one timestamp. The run used a lossless copy without the last packet. The intake rule is unchanged, so the app still refuses the file as recorded. That needs its own fix, since it could reject a game he played in.

## Limits

- His absence rests on the folder name. No film was reviewed for these two games.
- It refuses the wrong person for a whole game. It does not remove a team-mate's stretch from a game he plays in, and a steady lookalike would pass.
- "Not confirmed" also covers a game he played in a different kit. The pinned route needs the blue sleeves; the 2 and 9 July games, where he wore none, needed the number route.
- Only two full native-quality games where he plays, Spars and Dolphins, support the upper side of the cutoff.

After the runs: all pinned build hashes match, `check.py` passes, and `floor-run/events233.py` still gives 8.75 with 24/24 Maccabi and 12/12 plus 12/12 Ruzzty protected attempts. Opt-in only. No change to 8.75 or 7.00.

Reproduce from Baseline35-dev: `.venv/bin/python -I -B eval/film-first-refs/presence/check.py`. Run a game: `.venv/bin/python -I -B -u eval/film-first-refs/presence/launch.py "<film.mp4>"`.
