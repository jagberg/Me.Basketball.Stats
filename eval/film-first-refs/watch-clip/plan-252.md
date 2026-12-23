# Exp-252 · shots and rebounds with the exp-251 rules, one clean test at k = 4 · fixed before any k = 4 film or run exists

Justin gave standing permission for stills from the development games on 23 December 2026.

**Films.** All four games shifted by 4 frames, run through the unchanged app; moments from the unchanged `moments/propose.py` rules (`clean4.py`).
**Judges.** As exp-250: same sheets, questions and shuffling, fresh Claude sessions, at most 21 sheets each, shots and rebounds apart. One change: shot sheets now include the moments the build already credited, mixed in and not marked as such.
**Shots.** `join251.py 4`, "all, cut-off 95". Add judge shots at 95 or more. Drop a build shot whose own sheets all score under 20. The judge names free throws where it has a sheet at 50 or more. Before a first free throw (none in the previous 25 s), drop the last shot 8 to 40 s earlier, whoever credited it, unless our player has an offensive rebound within 6 s after that shot and before the free throw.
**Rebounds.** As exp-249 and 250, cut-off 80. The basket-centred sheets of exp-251 are not used.
**Bars.** Unchanged. Shots, of 55: pass at 47 or more with at most 5 extras; fail below 43 or above 10. Rebounds, of 17: pass at 13 or more with at most 3; fail below 10 or above 6. Between is not proven. The test passes only if both pass.
**References.** Frozen as they stand now. Disputed plays and moments sent for film review count as extras whatever the review finds.
**Scored once,** with no change after. Other cut-offs and the build alone are reported beside it.
**Limit.** The rules were written after seeing k = 2 and 3 on these same games and plays. A pass shows the method holds on different frames, not on a new game. This uses the last reserved shift.
