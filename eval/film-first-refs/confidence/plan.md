# Exp-280: a confidence for each stat, and a short list of clips to check

Written after seeing how many plays each shifted run loses and that the saved possible-play lists reach 143 of 150 of them, before fitting anything.

- **Data:** the 16 shifted runs (1 to 4 frames, four games). They hold real mistakes. The unshifted runs were tuned on these games, so they are reported but not used to fit.
- **Hidden plays:** every saved possible play with no matching credit gets a chance of being a missed play, per kind (field goal, free throw, offensive rebound, defensive rebound, turnover), from evidence already saved: his boxes, ball distance and rise, rim contact, uncertain rows, nearby credits.
- **Credited plays:** the chance of being right per kind, from the other games, pulled towards the average.
- **Stat confidence:** the chance that nothing behind that stat is wrong or missing.
- **Held out by game:** a game is never scored by numbers fitted on any run of itself. Choices are made on shifts 1 and 2. Shifts 3 and 4 are read once.
- **Pass, both on shifts 3 and 4:** (1) 30 clips of 8 s a game contain at least 70% of the plays the app missed or got wrong. (2) Stat confidence separates right from wrong with a ranking of at least 0.70, and has a lower squared error than always quoting that stat's usual rate.
- **Assists, steals, blocks:** at most one known play each. No number is given; they show "not enough evidence".
- **Limit known now:** same four games throughout, so this cannot prove anything for a new game. No film, cloud call or app change.

**Chosen on shifts 1 and 2, before opening 3 and 4.** Evidence from one run reached 41% of mistakes at 30 clips, so a second run of the same game, started one frame apart, is now part of the method. A play both runs credit is trusted more than one only one run credits, and a play only the second run credits goes high on the list. Hidden plays are ranked by a logistic fit on all plays, and nearby chances are added up. The pass mark is unchanged. Shifts 3 and 4 serve as each other's second run. A version with three extra runs is reported beside it, not chosen from.
