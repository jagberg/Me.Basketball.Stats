# Exp-246 · A local model watches each possible shot · result: fails its fixed rule, strong signal underneath

22 December 2026, Claude Code. [Plan, written first](plan.md) · [Answer-format addendum](addendum.md) · [Scores](k1.txt) · Shift of one frame, 165 moments, 24 true shots.

| | Found | Extras |
|---|---:|---:|
| Pinned build | 15 of 24 | 0 |
| Model alone | 22 of 24 | 73 |
| Both joined | 22 of 24 | 73 |

The rule was at least 19 found with at most 2 extras, and more than 4 extras fails. **It fails.** It says "he shoots" for 107 of 165 moments. Ranking: a true shot scores above another moment 87.6% of the time.

**Why, seen afterwards.** I looked at the nine highest-scoring false moments in each game.
- Twelve of the eighteen fall between 26:28 and 27:19, in the half-time break. In most of them he is plainly shooting, in warm-up. The model answered the question; the question never said the shot has to count.
- Spars 51:50.6 is the release already in dispute there.
- The other five show him near the ball in traffic. In two of those (both Dolphins) the marker jumps to another player.

**With the app's own break estimate** (`ruzzty_fusion.changeover`, no labels, already in the build: 25:35 to 27:01 on Dolphins, 26:23 to 27:53 on Spars) those moments drop out and the ranking rises to **95.9% on Dolphins and 95.5% on Spars**, with no training on either game. This was found after seeing the answers, so it is a lead and not a result. A cut-off learned on the other game then gives 16 of 24 with no extras. Adding the Exp-245 box measurements gives 21 of 24 with 11 extras.

Cost: 7.3 s a clip, 7.5 GB of memory, 8 to 12 minutes a game.
