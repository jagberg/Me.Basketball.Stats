# Exp-282: 3 December v Runamuk, a game he says he missed

Written and hashed on 26 December 2026, before any analysis code decoded the film.

- **Question:** does the Ruzzty route with the presence check credit #42 with anything when he is not playing?
- **Film:** the copy in his Drive, 1920 by 1080, 25 fps, 78,950 frames, 1.6 Mbit/s. The development films are 4.0 Mbit/s, so this is a compressed copy. He said himself that he was not in the game.
- **Build:** `presence/launch.py`, unchanged. One run. A completed run is not repeated.
- **Pass:** it finishes and credits no event to #42. Any credited event is a false credit.
- **It tests the 0.5 presence cutoff only if** at least 100 seconds are linked.
- **It cannot show** whether the app finds his plays when he does play. No change to 9.00 whatever the result. The team's stat sheet has no part in the pass rule.
