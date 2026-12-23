# Exp-250 · shots and rebounds with a cloud judge at k = 3, scored once · 23 December 2026

602 sheets (277 shots, 325 rebounds), 30 fresh Claude sessions. The plan was hashed before any k = 3 film existed; the sheets and keys were hashed before judging. All hashes matched before scoring (`plan-250.md`, `plan-250.sha256`, `plan-250-data.sha256`, `out/clean3-*`).

| | Found | Extras | Bar | Verdict |
|---|---|---|---|---|
| Shots, build alone | 32 of 55 | 2 | | |
| **Shots, build + Claude, cut-off 95 (fixed)** | **51 of 55** | **7** | 47, at most 5 | not proven |
| Rebounds, build alone | 6 of 17 | 0 | | |
| **Rebounds, build + Claude, cut-off 80 (fixed)** | **13 of 17** | **2** | 13, at most 3 | pass, with nothing to spare on finds |

**Overall: the test does not pass,** because both had to. Beside it, not chosen from: shots at 80 and at 50 both 51 + 8; rebounds at 95, 11 + 1, and at 50, 16 + 8.

The stricter shot cut-off did not carry over from k = 2, where it gave 5 extras. Claude scores the extras as high as real shots, so no cut-off tried separates them.

## Shots
By game: Elites 14 of 16 + 2, Dave's Army 14 of 15 + 4, Dolphins 12 of 13 + 0, Spars 11 of 11 + 1.

**Missed:** Elites 4:18.56 (judged 35) and Dave's Army 27:58.92 (judged 6). Elites 25:24.44 was judged 98, then removed by the fixed fouled-shot rule. Dolphins 41:36.24 had no sheet.

**Extras.** From the build: Elites 15:26 and Dave's Army 26:51. From Claude: Dave's Army 6:14 and Spars 51:50, both disputed plays; Elites 42:32 and Dave's Army 42:20, which separate judges also called shots at k = 2; and Dave's Army 42:32, new. The last three have no event in the film references and need a film check. They count as extras here whatever the check finds.

## Rebounds
By game: Elites 6 of 7 + 1, Dave's Army 2 of 3 + 0, Dolphins 3 of 5 + 1, Spars 2 of 2 + 0.

**Missed:** Elites 31:02.80 (disputed, judged 73 and 52), Dave's Army 44:46.92 (no sheet nearby), Dolphins 24:07.04 (58) and 41:29.20 (73).
**Extras:** Elites 42:18.96 (84) and Dolphins 25:33.48 (95). A separate judge also called the second at k = 1.

## Limits
Same four games and plays as k = 1 and 2, through different frames. This says nothing direct about a new game. k = 3 is now used; k = 4 is untouched.

**Departures.** Several judges listed top-level scratch folder names; none reports opening anything else. Many opened sheets in batches and wrote answers at the end. One rebounds judge scored sheets 46 and 57 with each other in mind, and one adjusted four scores by a point. A few used brief temporary files; two created and deleted `/tmp/x` without checking for an existing file.

No app change and no grade change. The pinned build hashes, event check and presence check still pass.
