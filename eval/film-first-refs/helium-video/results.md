# Exp-279: Gemini Helium on hard video pieces. Fails the pass mark.

One valid run, low setting, 5 frames a second, high detail, three pieces (118 s) of 29 November holding 10 checked plays.

- **Found 9 of 10 with 2 false plays.** The mark was 9 with at most 1. All five matched shots and free throws have the right make or miss, and the three matched field goals the right value.
- **Missed:** the made put-back at 28:30.4. So its box score for these pieces is 1 point and 0 of 4 field goals. The truth is 3 points and 1 of 4.
- **False:** an offensive rebound at 25:58.6 (a team-mate's) and a missed three at 28:07.8. Stills support neither.
- **Found one the app misses:** the contested defensive rebound at 31:02.8. The app finds the other nine with no false play here, but this is a game it was developed on.
- **Order wrong** in the scramble from 28:26: it put the rebound before the first miss. The match still holds inside the 3 s limit set beforehand.
- **Cost:** the weekly allowance went from 7% to 0% during this run, so 118 s cost about 7% or more. At that rate a 43-minute game at this detail is far over a week's allowance. The 5% floor was broken: the meter jumped from 7% to 0% between checks and the automatic stop came too late.
- **Runs that do not count:** 141 MB clip refused (limit 100 MB); 70 MB clip gave no frames, seen as `omitted: unavailable` by the high run and as a false "no plays" by the low run. An empty answer from this tool must not be read as a judgement.
- **Limits:** ten plays, one run, pieces cut around known plays, so false plays over a full game are unknown. No app or grade change.
- **Sent:** 118 s of game video without sound to Google, plus the two larger clips of the same six minutes, which were opened but reported as not delivered. Two sheets of stills from the same span were viewed by Claude.
