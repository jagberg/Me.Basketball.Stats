# Second look at single moments

Read the parts "A closer look" and "The teams" in `reader.md` (same folder) for the zoom tool and the players. For each moment in your list, look at the film around it (start about 5 seconds before, step 0.3 to 0.4, then closer where it matters) and answer from what you see. The times are neutral: nobody is telling you what was written before or that anything is wrong. Do not search for a score sheet or another play-by-play.

Use the official scoring rules:
- **Steal**: goes to the defender whose first touch (tip, poke or catch) caused the turnover, even if a team-mate picks the ball up. No steal if the ball goes dead out of bounds off the attacking team without a defender causing it.
- **Turnover, bad pass or lost ball**: a pass a team-mate could not reasonably catch is the passer's. A good pass that is dropped is the receiver's.
- **Block**: a defender's touch changes a real shot attempt, and the shot misses. If the ball was not yet going up as a shot, it is not a block.
- **Rebound**: goes to the first player to control the ball, or to a player who deliberately tips it to a team-mate. If the ball goes out of bounds before anybody controls it, it is a team rebound. A team rebound counts for the side that gets the ball.
- **Assist**: the last pass that leads directly to a made basket. Dribbles are allowed if the scorer goes straight to the basket without having to beat a defender by himself after a pause.
- **Three**: both feet behind the big white arc at take-off.

Write one JSON object per line: `{"t": the listed time in seconds, "happened": "one plain sentence", "kind": "shot|rebound|turnover|nothing|other", "team_lost": "W|M|null", "lost_by": number, "why_lost": "bad pass|lost ball|travel|out of bounds|other|null", "first_touch_by": "W5 or M20 or null", "picked_up_by": "...", "block_by": "... or null", "rebound_by": "W3, M5, W team, M team or null", "rebound_kind": "off|def|null", "shooter": "...", "value": 2 or 3, "made": true/false/null, "last_passer": "... or null", "seconds_held": number, "dribbles": number, "assist": true/false/null, "sure": 0 to 1}`. Leave out keys that do not apply.
Reply only with the number of lines and the times you could not settle.
