# Exp-276: 22 November, one test of the locked version. Failed, no box score

The untouched pinned app ran once on the camera file and stopped after 1,034.82 s with exit code 1. No report, box score or `analysis.json` was written, so the dead-ball check had nothing to read and there is no score out of 10.

- Cause: stage 100 (`after-release/observe.py`, line 78) had no throw to look at (`Scheduled 0 0`) and raised `ValueError: not enough values to unpack (expected 3, got 0)`. Exp-266 hit the same fault on an altered copy of 6 December. It was known and unfixed when this test started.
- By the plan a crash is the result. Hashes of the film, log and two partial files are in `outputs.sha256`.
- Two earlier attempts were refused by the name check before decoding; see `addendum.md`.
- The partial files hold unfiltered proposals for every player and are not a box score. They were opened only to see what had been saved: their event-type totals and first event, with no film or stat sheet.
- The 9.00 on the four development games is unchanged and has no support from an unseen game.
- A run with the crash fixed can be reported only as a separate, patched figure.

# Exp-277: patched run on the same film. At most 3.0 out of 10, wrong team

Not the locked version's test. With the empty-throw crash handled (`empty-throws/`), the app finished in 1,015.65 s. Output hashes: `outputs-patched.sha256`.

- **It followed the opponents.** The kit check chose "dark". #35's team wore light blue: the blue knee sleeves on the bench belong to that kit, and the credited plays I viewed show dark-blue players. I viewed eight moments, not every play.
- The report credits 34 field goal attempts (11 made), 3 free throws (2 made) and 28 points. The two finished Maccabi development games have 10 each.
- The league's highlight clip names total 15 points: one three, three 2-point clips and six 1-point clips. On 29 November and 6 December the same names add up to the film-checked 8 and 8 points. A clip can hold two free throws, so they give points, not a full shot list.
- Points, FG%, 3PT% and FT% are therefore wrong. The other six stats have nothing credited, and an empty stat earns at most 0.50 and only if he truly had none. **The ceiling is 3.0; the actual figure is unknown and probably lower**, since a full game with no rebound or turnover is unlikely. No full film reference was built, because it could not lift the result above 3.0.
- The dead-ball check was not run, a departure from the plan. It can only remove credits and cannot turn the other team's shots into his. No stills of this game were sent to separate judges. Two contact sheets were viewed by Claude Code in the cloud.

Cause: `kit_probe` decides from one 18-second sample starting at most 200 s into the film. Both kits here are blue. The check that would catch this is simple: is the player with blue knee sleeves in the chosen kit?
