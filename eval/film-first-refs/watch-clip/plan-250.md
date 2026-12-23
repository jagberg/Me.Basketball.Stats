# Exp-250 · shots and rebounds with a cloud judge, one clean test at k = 3 · fixed before any k = 3 film or run exists

Justin approved sending stills from about 620 moments of the four development games to Claude in the cloud for this test.

**Films.** All four games shifted by 3 frames, run through the unchanged app. The moment lists come from the unchanged `moments/propose.py` rules at k = 3.
**Shots.** As plan-248 (same sheet, question, 1.5 s and 8 s exclusions, fouled-shot rule), except the cut-off is 95. It was chosen on k = 2, where it gave 50 of 55 with 5 extras.
**Rebounds.** As plan-249 exactly, cut-off 80.
**Judges.** Fresh Claude sessions, at most 21 sheets each, shots and rebounds in separate sessions, order shuffled over all games.
**Bars.** Shots, of 55: pass at 47 or more with at most 5 extras; fail below 43 or above 10. Rebounds, of 17: pass at 13 or more with at most 3 extras; fail below 10 or above 6. Between is not proven. The test passes only if both pass. The build alone is reported beside each.
**References.** Frozen. The disputed plays and the moments sent for film review count as they stand now.
**Scored once.** Shot cut-offs 80 and 50 and rebound cut-offs 95 and 50 are reported beside it, not chosen from. k = 4 stays untouched.
**Limit.** These are the same four games and the same plays as k = 1 and 2, seen through different frames. A pass shows the method is steady, not that it works on a new game.
