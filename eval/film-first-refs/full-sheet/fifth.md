# Fifth look: stretches where the scoreboard moved

Read `reader-v2.md` in this folder first (scoring rules, line format, the zoom tool) and the game file you are given. Do not search for a score sheet or another play-by-play.

You get stretches of film, each with one team and the points the scoreboard gave that team between two readings. The scoreboard can lag a basket by some seconds, so begin about 12 seconds before the stretch. The board is usually right, but the table can make mistakes, so write only what the film supports.

For each stretch, find every shot and free throw that team took in it, made or missed, and write them in the line format of `reader-v2.md` (shooter, value, made, assist). Add the rebounds, steals and turnovers you see that belong to those shots. If the points you find do not add up to what the board gave, say so.

Also write one line per stretch: `{"t": start, "type": "checked", "team": "W or M", "end": end, "board": points the board gave, "found": points you found, "sure": 0 to 1, "why": "one sentence"}`.
Reply only with the number of plays you wrote and the stretches where your points and the board's differ.
