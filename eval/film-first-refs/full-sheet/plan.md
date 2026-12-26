# Exp-284: match the whole stat sheet for 3 December

Written 26 December 2026, before any count was made.

**Target.** Ruzzty's team line on the season sheet, then each player's line: points, offensive rebounds, defensive rebounds, field goals, threes, free throws, assists, steals, blocks, turnovers.

**Marks, set now.**
- *Exact*: the same number.
- *Close*: within 1, or within 10% of the sheet if that is more.
- *Traceable*: every counted event has a film time. Totals that agree without traceable events do not count as a match.
- *Better than guessing*: a method must beat the control below on total error.

**Control.** Guess each stat as Ruzzty's average over the other nine games on the sheet. A method that does not beat this has learned nothing about the game.

**Timed check.** The sheet's substitution table gives the score at seven moments. Points by stretch must fit, not only the final score.

**Rules.** Whoever or whatever reads the film never sees the sheet. The sheet is opened only by the scorer. No play is edited to make a total fit. A disagreement is settled by looking at the film again without being told which way the sheet leans, or stays a disagreement. A stat that cannot be read stays blank.

**Stop rule from Justin.** At least five experiments that do not work, and a check that nothing left to try would change the result.

## Added 27 December, after the 22 October first read and before its second look
The first read of 22 October (3 of 13 exact, 7 of 13 close) is kept as it is. Two results will be reported for the second look:
- **Frozen**: `ask.py`, `second.md` and `merge.py` exactly as hashed.
- **Wider**: the same looks plus every shot and free throw that was less than 0.8 sure, either team. Where the second look is at least 0.7 sure, it may also change whether a listed shot went in, its value and its shooter. This is a new rule, so a good result here needs a third game before it counts.

## Added 27 December: version 3, and a third game chosen before reading it
Version 3 is `ask.py` (wider lists), `second.md`, `third.md` and `finish.py`. It was shaped with both earlier sheets known, so its scores on 3 December and 22 October do not count as proof.
The proof game is 17 September v Cartel. I know its team line from the season sheet (it has been a test game for the shot counter). No reader sees it, no player line has been looked at, and nothing changes after its first read starts. Pages now keep both rims in the picture (TOP 60), because the earlier layout cut them off in this gym.
Pass: at least 10 of 13 team totals close, and Ruzzty points within 2. Control: guessing the average of the other nine games.

## Correction during the 17 September first read
My game file called a W player in a white T-shirt a referee. Six readers, working alone, reported that he plays for W, and wrote his plays with no name. He is the only W player nobody could find a number for, and 8 is the only name left over, so he is 8. The first read stays as written. The second and third looks use `game-2026-09-17-fixed.md`. Unnamed W shots, steals, blocks and turnovers whose note describes that man are named 8. Team totals do not change from this.

## 17 September result and version 4 (added 27 December, after scoring)
Version 3 failed the 17 September pass mark: 8 of 13 close (needed 10) and 44 points against 51 (needed within 2). The first read alone had 6 of 13. From here 17 September is a development game.

The play list had nine places where possession did not add up, against none on 3 December and three on 22 October. Several were stretches where a reader had said the ball left the picture and nothing was written. Version 4 adds one rule, which reads no sheet: `gaps.py list` finds every such break and every silence over 24 seconds (half-time left out), a fourth look (`fourth.md`) follows the ball through each, and `gaps.py fill` adds what it found at 0.5 sure or more.
Run on all three games. Keep it only if 17 September gains and neither other game loses a close stat. A gain here is not proof: that needs one more unseen game.

Also rule 6 in `finish.py`: one team cannot score twice within 4 seconds, so the shot the first read called a miss stays a miss. Found as a break in the 17 September list (a miss, a rebound and a tap-in by the same player had become two baskets).

## Proof game two: 26 November v Team Wolves (written before any reader saw it)
Why this game: the film starts at the tip-off (17 September and 5 November start in the middle of play), it has a sheet, and a lit scoreboard for this court is in view about every 18 seconds. Only who played was taken from the sheet.

Two box scores, both by rule, both scored once:
- **Version 4**: first read (same model and instructions as 17 September), second look, third look, fourth look, no scoreboard.
- **Version 5**: version 4 plus the scoreboard. One reader reads the board pictures (`board.md`) without the play list. `boards.py` lists each stretch where the list and the board disagree on points. A fifth look goes back to those stretches, knowing only by how many points the board moved, and its plays replace the listed shots of that team there. `score.py` is unchanged.

Pass mark, the same as before, for each version: at least 10 of 13 team totals close, and Ruzzty points within 2. The control is again guessing the average of the other nine games.
Whatever the result, no rule changes after this score for this experiment.

## Correction during the 26 November first read
My game file listed six players. Seven played: 50 was left out because that row is missing from the sheet's text layer, and I read a missing row as "did not play". Two readers reported a shirt that clearly read 50. I checked the played column again without looking at any numbers, wrote `game-2026-11-26-fixed.md`, and told all fourteen readers while they were working or straight after. No rule, scorer or instruction changed, and nothing had been scored.

The replace rule for version 5 is in `fifth.py`, with the reader note `fifth.md`. Written after the first read and before any closer look came back, with nothing scored.

## Scoreboard check corrected before any closer look or score (26 November)
I had assumed Ruzzty were LIGHT on the board. Compared with the first read (film against film, no sheet), nearly every basket landed on the other side, so Ruzzty are DARK there. `boards.py` now picks the way round that leaves fewer disagreements. Its stretches now start after the last play already on the board, because the self-check in `fifth.py` showed a counted basket could be counted twice. With that, the first read and the board disagree in 15 stretches.

## 26 November result
Both versions missed the pass mark by one stat: 9 of 13 close (needed 10). Points passed: 54 without the scoreboard and exactly 52 with it, against 52. Version 5 also has the other team's 54 exactly. Control 6 of 13. Off: offensive rebounds 7 (sheet 4), assists 21 (18), steals 6 (10), turnovers 11 (13). By player, 82 of 91 numbers are close and 61 exact. 26 November is now a development game.

## Version 6 (written after four scores, tuned on those four games)
`six.py` adds three rules and reads no sheet:
1. An assist needs the shooter to have held the ball 2 seconds or less.
2. A block needs 0.8 confidence.
3. Both teams have the same number of possessions, so Ruzzty's turnovers are what balances them. No tuned number: possessions are attempts minus offensive rebounds plus 0.44 of free throws plus turnovers, the usual formula.
On the four games it gives 13, 11, 11 and 11 of 13 (before: 12, 11, 9, 9). That is not proof, because the rules were picked with the sheets open. Rule 3 gives a team total only. It cannot say who lost the ball.

## Proof game three: 15 October v Penetrators (written before any reader saw it)
Why this game: the film has the tip-off and the final whistle, there is a sheet, and the scoreboard for this court is in view. Only who played was taken from the sheet for the readers.
Said openly: when I opened the season page to score 26 November, the team line of every game was on it, this one included. So I have seen the answer. The readers have not, and every merge is done by the frozen scripts. I make no choice about any play.
- First to fourth look as on 26 November, then the scoreboard and fifth look, then `six.py`. Same instructions and models.
- The scoreboard is used only if its last reading is within 10 points of the first read for both teams. If not, it belongs to another court and version 6 is built on version 4.
- **Pass mark for version 6**: at least 10 of 13 team totals close, Ruzzty points within 2, and no fewer close totals than the version it is built on.
- Scored once. No rule changes after it for this experiment, whatever the result.

## 15 October result (added after the one score)
Version 6 failed: 9 of 13 close (needed 10) and 63 points against 60 (needed within 2). It was one better than the version it is built on (8). Control 3 of 13. No rule was changed after the score. See `results.md`.
