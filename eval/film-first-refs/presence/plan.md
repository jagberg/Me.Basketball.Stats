# Exp-242 · Confirm the player is there before following anyone

Claude Code, 22 December 2026. Written and hashed before any analysis code decoded the 23 July or 6 August films.

**Question.** Exp-241 followed team-mate #9 for about 275 s in a game #42 missed. Can the app notice that nobody it follows is really #42, say so, and finish cleanly?

**Cause.** The link step trains a game-local appearance model on whoever looks most like #42. With him absent the examples are a mix of other people, so it follows several of them in short bursts. An earlier absence game (19 November v Whatever) then crashed on an empty release schedule.

**Rule.** After the pinned link step, join linked seconds no more than 3 s apart. If fewer than half of all linked seconds lie in stretches of 15 or more linked seconds, the player is not confirmed. Write a report with no events, no positions and every stat null. Otherwise change nothing.

**How it was chosen.** On saved links only. Played: Spars 0.985, Dolphins 0.913, their 720p number-route copies 0.966 and 0.872, 2 July 0.822, 9 July 0.848. Missed: 3 September 0.126, Whatever 0.114, its reduced copy 0.000, Aces 0.07 (links rebuilt with a constant sideline). The cutoff is near the middle of the gap. The four number-route runs are weaker evidence because that route already keeps only clustered reads. A blue-knee and white-shorts kit check was tried first and rejected: Aces 0.49 and reduced Whatever 0.52 overlapped reduced Dolphins at 0.52.

**Development runs, before the unseen films.**
1. Spars end to end. Must reproduce the saved `run163-S` events, stats and positions exactly.
2. Whatever end to end. Must exit 0 with the not-confirmed report where it used to crash.

If either fails, fix it and repeat both before touching the unseen films.

**Unseen test.** 23 July 2026 v Spars and 6 August 2026 v Drunken State, original camera files repackaged from MKV to MP4 without re-encoding. Never decoded by any analysis code here. One run each.

**Pass.** Both runs exit 0, credit nothing and report the player as not confirmed. If a run confirms a player, that is a failure of the rule unless film shows #42 really played. Outputs are hashed before anyone looks at film.

**Limits known in advance.** His absence rests on the folder name. This tests refusing the wrong person, not finding the right one. A steady lookalike followed for long stretches would pass the rule. It judges the whole game, so it does not remove a team-mate's stretch from a game he plays in. No change to 8.75 or 7.00 whatever the result.
