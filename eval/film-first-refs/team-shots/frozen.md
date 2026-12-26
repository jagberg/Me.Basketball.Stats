# Exp-283: the frozen rule, before the check games

26 December 2026. The [plan](plan.md) and its pass mark are unchanged.

- **Rule:** `watch.py` follows the basket, `ball.py` finds the ball, `net_model.py` calls each ball path a make, a miss or not a shot, `total.py` groups them, and `sides.py` picks Ruzzty's end. `check.py` runs all of it.
- **Model:** three small networks taught on all four tuning games (`labels.json`). Kept outside the repository; its hash is in `frozen.sha256`.
- **Tuning games, each judged by a model taught on the other three (tries, makes, app/sheet):** 3 September 65/74 and 26/26; 17 September 62/69 and 19/27; 8 October 70/70 and 26/16; 22 October 65/79 and 18/24. The not-a-shot cut-off of 0.3 was picked on these totals. The model is wrong on 24 of 253 labelled makes and misses.
- **Expected: fail.** Tuning meets the makes mark on one game of four. At the 17 September and 22 October gym the camera lags on fast breaks, so some baskets are never in the picture. The check games are run anyway because Justin asked for them and to measure the error honestly. Afterwards they become tuning games.
- **3 December** uses the full-quality film that arrived on 26 December, not the smaller copy used in Exp-282.
- 19 November and 24 September stay unopened.
