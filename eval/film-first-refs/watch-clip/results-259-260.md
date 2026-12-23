# Exp-259 and 260: two-look rebounds, and the app pooled over four frame phases

Shifted copies of the four development films, unchanged scorer. These films have been used many times, so all of this is development.

| | judge at k = 3 | judge at k = 4 |
|---|---:|---:|
| App alone at that phase | 3.00 | 2.75 |
| Exp-254 shots and details, one-look rebounds | 5.25 | 4.25 |
| Exp-259, second closer look at rebounds | 5.25 | 4.50 |
| App pooled over phases 1 to 4, no judge | 5.50 | 5.50 |
| Exp-260 recipe, as planned | 5.50 | 6.50 |
| Exp-260b, pooled credits through the exp-251 joining rules | 5.25 | 6.50 |

- **259 passes its rule, narrowly.** Finds go from 25 to 26 of 34 over the two shifts, other credits from 3 to 2.
- **260 does not pass.** It needed 6.00 at both. 260b was written after seeing that result and does not fix k = 3.
- Pooling uses only the app and stays offline, but means four app runs a game. Any three phases score 4.50 to 6.00, any two 3.50 to 4.75. An earlier test with two phases also gave 4.75.
- Errors left at k = 4 (`combo2.py 4`): nine missed events (three shots, three turnovers, two rebounds, one block), two extra shots that are the disputed releases, and one wrong shot result.
