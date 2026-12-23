# Exp-251 · fewer false shots, on judged k = 2 and 3 · 23 December 2026

Development work. The rules were written after seeing these results, so nothing here is a test.

| Shots, of 55 | k = 2 | k = 3 |
|---|---|---|
| Build and judge, no rules | 51 + 8 | 52 + 9 |
| With the old fouled-shot rule | 50 + 5 | 51 + 6 |
| And the judge can veto the build | 50 + 4 | 51 + 5 |
| **And the new fouled-shot rule** | **50 + 3** | **52 + 4** |

`join251.py` with cut-off 95 throughout. The second row is close to, but not the same as, the exp-248 and exp-250 scoring: at k = 3 that gave 51 + 7 and this gives 51 + 6. The one-extra difference has not been traced.

**Veto.** 74 sheets of the build's own credits (`veto.py`, four fresh judges). The build's false Dave's Army 26:51 scored 1.2 and 1.0: a team-mate shoots. Every real one with a sheet scored 60 or more. The judge also marked as free throws two real ones the build had called field goals.

**Fouled-shot rule.** It now also covers shots the build credited (Elites 15:26), and leaves a shot alone if our player rebounded it before the foul (Elites 25:24). k = 2 has no judged rebounds, so the second part cannot act there.

**What is left.** k = 3: Elites 42:32, Dave's Army 42:20, and the disputed Dave's Army 6:14 and Spars 51:50. k = 2: the same without 42:20. All are with film review or disputed.

**Did not work: basket-centred rebound sheets** (`wideboard.py`). 50 sheets for k = 3 moments with no box for our player. The one real rebound among them, Dave's Army 44:46.92, scored 24, and nothing scored above 37. Judges could not read the number or the sleeves. Not used.
