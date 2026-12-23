# Exp-275: packaged dead-ball check, end to end. Pass at 9.00

Unchanged app, unchanged scorer, unchanged references, original films. The check is a separate step after the app and is off unless someone runs it.

| Game | App alone | With the check |
|---|---:|---:|
| 29 November, The Elites | 9 | 9 |
| 6 December, Dave's Army | 9 | 10 |
| 8 October, Spars | 9 | 9 |
| 22 October, Dolphins | 10 | 10 |
| Average, assists capped at 0.50 | 8.75 | **9.00** |

- One field goal in 43 is no longer counted: 6 December 6:14.04, reads 76, 82, 72. The player ruled it was whistled dead.
- 8 October 51:50.00 gets 42, 68, 45 and stays counted. The player ruled it was after time, so that cell is still wrong.
- Every other field goal scores 12 or less. None in the references is removed.
- Pinned event check, build hashes, presence check and both 24-shot checks pass on the app, which is unchanged.

What this does not show:

- The gain is one play, and the question was chosen knowing that play. Whether the check finds new dead-ball shots in a new game is untested.
- That play is one of the 24 protected Maccabi releases. The app still credits it; the box score after the check does not.
- Two possible three-point misses and seven other moments may be missing from the references. If the two threes are real, 9.00 becomes 8.00.
- On films shifted by a few frames the app alone scores 2.75 to 4.25, and 5.50 with four shifts pooled. A new game may land nearer those figures than 9.00.

Locked files: `locked.sha256`. Run `live.py demo` for the self-check.
