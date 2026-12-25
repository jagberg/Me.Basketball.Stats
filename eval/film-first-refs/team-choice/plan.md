# Exp-281: choose #35's team from his knee sleeves

Written before any measurement, 25 December 2026. On 22 November the app chose the kit from one 18-second colour sample and followed the opponents.

- **Idea:** he is the only player with blue knee sleeves. Over the whole film, compare how often a body in each kit shows a sleeve. Uses body crops the app already saves, and its existing sleeve measure (`fuse.knee`).
- **Choose the rule on** 29 November (light) and 6 December (dark). **Check on** 22 November (light), used for this once the rule is fixed.
- **Pass mark:** right kit on the full film for all three games, and on 29 November and 6 December for all four shifted runs. Split into six equal parts, no part of any game may name the wrong kit; blank is allowed. 22 November must be right without changing the rule after seeing it.
- If the evidence is weak or the two kits are close, the answer is "unsure" and the stats should be blank.
- **Limits known now:** three games and only two of them independent of the failure. No full rerun is part of this step.

## Rule fixed after 29 November and 6 December, before 22 November

The plain rate per body did not separate 6 December (5.2% dark, 4.2% light). Fixed instead: count pictures with exactly one sleeved body in a kit (`knee` at least 0.65), less pictures with several. The larger count wins if it is at least twice the other, at least 60 over a film (20 in a sixth), and pictures with several are at most a quarter of those with one. Otherwise unsure. Code: `choose.py`, hash in `frozen.sha256`.

## Result of the fixed rule, and the next step (written before the next run)

22 November came out "unsure" in every part (light: 2,626 pictures with one sleeve and 1,631 with several; dark: 14 and 0). That misses the mark. Both teams wear blue there, so both count as "light" and blue shorts pass as sleeves. Learning each film's own shirt colours (`colours.py`) did not separate them either.

Next: one run on 22 November with the kit given as light (`told_bench.py`). It asks whether naming the shirt is enough. The film is no longer unseen, so this is a diagnosis and not a score. **Mark:** credited points within 3 of the 15 in the league's clip names (it was 28 on the wrong team). If it misses, giving the kit is not a fix by itself, because the opponents' blue also passes the light-shirt test.
