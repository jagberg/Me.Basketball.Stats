# Exp-284: can a film reader match the whole stat sheet?

26 and 27 December 2026. Plan, pass marks and corrections are in `plan.md`.

## Answer
Not all of it, and not reliably enough to pass a fair test. Points, field goals, threes and free throws come out close in every one of the five games. Offensive rebounds, steals and turnovers do not. On games nobody had tuned for, it gets 8 or 9 of the 13 team totals close. The pass mark was 10.

"Close" means within 1, or within 10% of the sheet if that is more.

## Method
A cloud vision model (Claude) reads pages of stills and writes a play-by-play. Later readers go back to unclear moments, close misses and free throws, gaps in possession, and stretches where the scoreboard disagrees. Fixed scripts merge the answers and count. No reader sees the sheet, and only the scorer opens it.

## The fair tests
| Game | Version | Close of 13 | Points, film / sheet | Always guessing the average | Result |
|---|---|---|---|---|---|
| 17 September | 3 | 8 | 44 / 51 | 3 | failed |
| 26 November | 4 | 9 | 54 / 52 | 6 | failed by one stat |
| 26 November | 5 (scoreboard) | 9 | 52 / 52 | 6 | failed by one stat |
| 15 October | 6 (three more rules) | 9 | 63 / 60 | 3 | failed by one stat, and points one too many |

The team lines of all games were on the season page opened to score 26 November, so the 15 October totals had been seen by the session that ran the test. The readers had not seen them, the merge scripts were frozen, and no play was chosen by hand.

## All five games with the final version
| Game | Close | Exact | Not close, film / sheet | Fair test of this version? |
|---|---|---|---|---|
| 3 December | 13 | 9 | none | no, tuned on it |
| 22 October | 11 | 3 | assists 20/18, blocks 0/3 | no, tuned on it |
| 17 September | 11 | 3 | offensive rebounds 7/3, steals 10/12 | no, tuned on it |
| 26 November | 11 | 8 | offensive rebounds 7/4, steals 6/10 | no, tuned on it |
| 15 October | 9 | 2 | offensive rebounds 9/7, defensive rebounds 40/35, steals 9/11, turnovers 17/13 | yes |

By player, 15 October: 72 of 78 numbers close, 50 exact.

## Which stats can be trusted
Games close out of five, final version:

| Every game | Four of five | Two of five |
|---|---|---|
| points, field goals made and tried, threes made and tried, free throws made and tried | defensive rebounds, assists, blocks, turnovers | offensive rebounds, steals |

Four of the five games helped choose the rules, so the middle column flatters the method. Turnovers show it: exact on all four tuned games, then 17 against 13 on the new one.

Where the scoreboard is on film (two games) its last reading gives both teams' points exactly: 52-54 and 60-75.

## What did not work
1. Rebounds, turnovers and steals from which way the camera swings.
2. A cheaper reader without the zoom tool.
3. Checking the reader play by play against the old shot counter.
4. A possession check alone on the first two games.
5. An offline 27B vision model.
6. Dropping plays with low confidence.
7. A second look that may not change whether a shot went in.
8. A separate confidence cut for each stat, tuned on the other games: 50 close stats of 65 against 49.
9. Correcting each stat by the usual film-to-sheet ratio: 51 against 49, and one game gets worse.
10. A steal for every live turnover by the other team: close in one of five games.
11. The average of the first and later readings: 49 against 49.
12. The middle value of all versions: 50 against 55 for version 6.
13. Version 3 on an unseen game.
14. Versions 4 and 5 on an unseen game.
15. Version 6 on an unseen game. Its turnover rule, right on four games, missed by four.
16. Counting an offensive rebound only when seen twice, on top of version 6: one more close stat in one game, nothing in the other four.

## Would anything else change the outcome?
- **A ceiling.** Picking, with the sheet open, the best version for every stat gives 13, 11, 11, 11 and 10 of 13. That is cheating, and it still matches the full sheet in only one game of five.
- **More looks do not move the stuck stats.** Steals on 26 November are 6 in every version (sheet 10). On 15 October they are 9 in every version (sheet 11) and listed turnovers are 17 in every version (sheet 13).
- **The sheet is one person's judgement.** Assists, steals, blocks and tipped rebounds have no single right answer on film, and earlier games showed plays the sheet left out. On 15 October one player appears to catch one more miss on film than the sheet gives them.

This covers these pictures and this kind of reader. It does not prove that no other camera or method could do better. What could change it is new information: a camera at each rim, or a second person scoring the same game, which would show how closely two people agree.

## Known errors on 15 October
- A three at 39:33 was called good by three readers. The ball drops outside the rim, the scoreboard did not move and the sheet does not have it. The locked rule keeps the listed play when the last look and the board disagree. Taking the points from the board would have given 60, but still 9 of 13.
- Four Ruzzty blocks were listed. The confidence rule kept one, and the sheet has two.

## Corrections made along the way
- 17 September: a player in a white T-shirt was taken for a referee.
- 26 November: number 50 was missing from the roster.
Both were fixed openly before scoring. Details are in `plan.md`.

## Limits
- This does not run in the offline app and does not change its grade.
- Stills from all five games went to Claude. No video did.
- A game takes about 25 readers and roughly 5 to 6 million tokens (an estimate).
- 24 September and 19 November were not read.
- The reader notes and per-game notes stay on the Mac, because they describe players.
