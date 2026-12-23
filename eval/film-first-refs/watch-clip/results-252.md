# Exp-252 · shots and rebounds with the exp-251 rules at k = 4, scored once · 23 December 2026

641 sheets (314 shots, 327 rebounds), 31 fresh Claude sessions, about 4.9M tokens. The plan was hashed before any k = 4 film existed; sheets and keys were hashed before judging. All hashes matched before scoring (`plan-252.md`, `plan-252.sha256`, `plan-252-data.sha256`, `out/full4-*`, `out/score252-*.txt`).

| | Found | Extras | Bar | Verdict |
|---|---|---|---|---|
| Shots, build alone | 35 of 55 | 2 | | |
| **Shots, build + Claude, cut-off 95 (fixed)** | **51 of 55** | **2** | 47, at most 5 | pass |
| Rebounds, build alone | 7 of 17 | 0 | | |
| **Rebounds, build + Claude, cut-off 80 (fixed)** | **12 of 17** | **1** | 13, at most 3 | not proven, one short |

**Overall: the test does not pass,** because both had to. Beside it, not chosen from: shots at 80 and at 50 both 51 + 5; rebounds at 95, 10 + 0, and at 50, 16 + 6.

## Shots
By game: Elites 15 of 16 + 0, Dave's Army 15 of 15 + 1, Dolphins 10 of 13 + 0, Spars 11 of 11 + 1.
**Missed:** Elites 4:18.56 (judged 27); Dolphins 11:56.28 (only a sheet 1.6 s early, judged 7), 41:36.24 and 42:21.30 (no sheet for either).
**Extras:** both are disputed plays, Dave's Army 6:14 (Claude) and Spars 51:50 (build).
**The rules.** Without them, the same answers give 51 + 6. The veto removed one false credit, Dave's Army 26:51 (judged 3).
**Partly luck.** The three moments awaiting film review scored 86, 94 and 93, just under the cut-off; two of them had counted as extras at both k = 2 and 3. At cut-off 80 the total is 51 + 5, still inside the bar.

## Rebounds
By game: Elites 6 of 7 + 0, Dave's Army 2 of 3 + 0, Dolphins 2 of 5 + 0, Spars 2 of 2 + 1.
**Missed:** Dolphins 13:49.08 (judged 74), 24:07.04 (52), 41:29.20 (72); Elites 31:02.80 (disputed, 50); Dave's Army 4:11.04 (no sheet).
**Extra:** Spars 30:08.24 (84).
Four of the five misses had a sheet scoring 50 to 74, so the judge saw something but fell short of the cut-off. Lowering it to 50 finds them and adds five more false calls.

## Across the shifts
Rebounds: 14 + 1, 13 + 2, 12 + 1 at k = 1, 3, 4, with the same question and cut-off. That looks like one method finding about 13 of 17 and landing either side of the bar, not a trend. Shots: 50 + 3, 52 + 4, 51 + 2 at k = 2, 3, 4 with the current rules; only the last was a test.

## Limits
Same four games and plays every time, and the shot rules were written after seeing k = 2 and 3. This says nothing direct about a new game. No reserved shift is left, so further work on these games is development only. Make or miss, assists, turnovers, steals and blocks were not judged.

**Departures.** Judges listed the names of their own sheets or tried both file suffixes. Several opened sheets in batches and wrote answers at the end. One created and deleted an empty `/tmp/x` without checking for an existing file. None reports opening anything else.

No app change and no grade change. The pinned build hashes, event check and presence check still pass.
