# Exp-247 · Closer clips and a learned judge · closed at 04:30, 23 December 2026

Claude Code. All numbers here are k = 1, seen while choosing. The k = 2 test has not been scored.

| Tried on k = 1 | Result | Kept |
|---|---|---|
| Three rewordings of the question, and their averages | No better than the first wording | No |
| Tight crop, 2.8 body heights | Dolphins ranking 0.89, was 0.96 wide | No |
| Middle crop, 4.5 heights, Ruzzty | 0.91 and 0.95 among clips leaning towards his shot | Yes |
| Same crop on Maccabi, first look | 0.80 Elites, 0.69 Dave's Army over all moments. The fixed bar calls below 0.80 "does not carry" | Kept, joined with other answers |
| Does the shooter wear blue sleeves on both knees | Best single answer on Maccabi: 0.74 and 0.85 | Yes |
| Is this live play | 0.53 and 0.17 | No |
| Learned on the other three games, joined with the build, out of 55 | 41 to 43 found, 3 to 8 extras. Build alone: 39 with 2 | Yes |
| Each game on its own scale | 40 to 42 found, 2 to 9 extras | No gain |
| Drop only the last possible shot before his free throws, and the first 8 s of film | One or two fewer extras | Yes |
| Ball closeness, hold time, rise | 39 to 44 found, 2 to 7 extras over eight settings | Within noise |
| Model boxes the shooter in plain whole pictures | Boxes land on empty floor or the referee in 6 of the 12 looked at | No |

With the best cut-off picked in hindsight the ceiling is 45 to 47 with 3 to 7 extras. The pass mark is 47 with at most 5, so on k = 1 this recipe does not reach it.

The 8-second rule was written after seeing a warm-up shot at 0:04 and 0:03 in the two Maccabi films. It needs a proper tip-off estimate before it could ship.

## Rebounds, k = 1

77, 81, 60 and 121 clips. Joined with the build: 8 of 17 with 3 extras. Build alone: 7 with none. **No gain.** The model sees that he holds the ball, not that he was first to it after a miss. The top false calls look like ordinary catches. Three of the 17 have no clip within reach or only a distant one.

## Second model

Molmo2-8B, 4-bit, Apache-2.0, `mlx-community/Molmo2-8B-4bit` at `4fcbe926577641af12aa5086cf5c292db9dd9730`. Weights only, none of the publisher's code files. Same clips and questions as the first model (`molmo.py`, `duo.py`).

Shots found out of 55, plus extras. Weights and cut-offs come from the other three games.

| Judge | Answers | Hidden states | Both |
|---|---|---|---|
| First model | 41 + 4 | 42 + 6 | 41 + 3 |
| Molmo2 | 41 + 6 | 39 + 4 | 41 + 6 |
| Together | **43 + 4** | 43 + 19 | 43 + 10 |

Best row by game: Elites 12 of 16 with 0 extras, Dave's Army 12 of 15 with 2, Dolphins 9 of 13 with 0, Spars 10 of 11 with 2. With the cut-off picked in hindsight it reaches 46 with 3.

Molmo2 alone is no better than the first model. Together they gain about two shots, but that is the best of nine rows on moments already used for choosing, so it may be chance.

## Decision

The bar is 47 found with at most 5 extras. Nothing here reaches it, so no recipe was frozen and the k = 2 test was not scored. Part of the first model's k = 2 answers for The Elites exist (47 of 86 clips), and nobody has compared them with the film references. The app is unchanged and so are the grades.
