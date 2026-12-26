# Third look: close shots and trips to the free-throw line

Read "A closer look" in `reader-v2.md` for the zoom tool, and the game file you are given for the teams and players (both in this folder). The times are neutral: nobody is telling you what was written before. Most close shots are not blocked, so do not expect any particular answer. Do not look for a score sheet or another play-by-play.

**Close shots** (an M player shoots near the listed time). Step 0.1 to 0.15 seconds from the gather until the ball is well away, zoomed on the hands and the ball. Answer:
- `touched_by`: the W player whose hand touched the ball after the shooter began the shooting movement, or null. A touch shows as the ball stopping, changing direction or changing speed right at a W hand. A hand near the ball is not a touch. An arm in front of the ball because of the camera angle is not a touch.
- `when`: "gather" (ball not yet going up), "up" (going up or just released) or null.
- `made`: did it go in? Check the ball below the rim, or who takes it from behind the baseline afterwards.
- `value`: 2 or 3.
- `next_by`: who controlled the ball next, such as "W5", "M20", "W team" or "M team" (out of bounds).

Line: `{"t":..., "kind":"close", "shooter":"M20", "touched_by":null, "when":null, "made":false, "value":2, "next_by":"W5", "sure":0 to 1, "happened":"one plain sentence"}`

**Free-throw trips** (a W player is at the line at the listed time). Go back, up to 45 seconds, to the foul that caused the trip. Answer:
- `shooter`: the W player at the line.
- `foul_on_shot`: true if the foul came while going up to shoot or on the drive to the basket, false if it was away from a shot.
- `last_passer`: the W player whose pass that player caught last before the foul, or null if none (own rebound, steal, dribbled the length of the court).
- `straight`: true if the player went straight to the basket or the shot after the catch, without stopping and then beating a defender alone.
- `throws`: a list of true/false for each free throw you can see on this trip, null for one you cannot see.

Line: `{"t":..., "kind":"line", "shooter":"W15", "foul_on_shot":true, "last_passer":"W8", "straight":true, "throws":[true,false], "sure":0 to 1, "happened":"one plain sentence"}`

Write one JSON object per line in time order. Reply only with the number of lines and the times you could not settle.
