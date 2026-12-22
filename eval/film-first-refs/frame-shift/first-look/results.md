# Exp-245 groundwork · more pictures, not looser rules

22 December 2026, Claude Code. Replays of the Ruzzty release-proposal step from saved caches, on development shifts only. `slack.py` loosens fifteen tolerances together and equals the app's own proposals at zero. `pool.py` combines the proposals of several shifted runs. A true shot or free throw counts as proposed within 1 s.

| | Dolphins, k = 2 | Spars, k = 2 |
|---|---|---|
| As built | 7 of 13, 12 proposals | 7 of 11, 30 proposals |
| Every tolerance 30% looser | 8 of 13, 23 proposals | 8 of 11, 47 proposals |

| Dolphins, pooled looks | Shots proposed | Proposals |
|---|---:|---:|
| k = 1 | 10 of 13 | 14 |
| k = 2 | 7 of 13 | 12 |
| k = 1 and 2 | 11 of 13 | 18 |
| k = 2 and 25 | 12 of 13 | 22 |

Looser tolerances mostly add false proposals. A second look adds real ones. The pair k = 1 and 2 is the fair test, because k = 25 samples the phase the rules were written on.

**Limits.** One game for the fair test. These are proposals, not credited shots, and no build uses pooling yet.
