# Reading a scoreboard

You get pages of small pictures of a lit scoreboard, each with its film time (minutes:seconds). The top line is the game clock. The yellow digits are team fouls. The red digits at the bottom are the scores: LIGHT on the left, DARK on the right. A glass backboard often hides the left digit of the LIGHT score. Scores never go down, except when the table corrects a mistake, and they rise by 1, 2 or 3 per basket or free throw.

Read every picture. Write one JSON object per line: `{"t": film seconds, "clock": "m:ss or null", "light": number or null, "dark": number or null, "sure": 0 to 1}`. Give `light` in full only when you can work out the hidden digit from the pictures before and after it, otherwise null. Skip pictures without a scoreboard. Glowing digits can have dark centres or smear: compare with the pictures next to it before you decide. Do not guess a digit you cannot read.
Reply with the number of lines and any place where the score seems to go down or jump by more than 6.
