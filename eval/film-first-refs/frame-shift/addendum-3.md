# Exp-244 addendum 3 · what the k = 25 control showed, and a last one at k = 50

Written 22 December 2026 after the k = 25 control and before any k = 50 run.

**k = 25 result.** N 22, Q 12 (2 with a wrong detail), 34 of 48, no extras. Unresolved by the fixed reading, so stage outputs were compared before changing anything.

**First divergence.** The Ruzzty route starts by writing its own 960 by 540 copy of every fifth frame with libx264, ultrafast, CRF 15, a full picture every ten written frames (`one-run/pipeline.py`, `proxy`). Ten written frames are 50 source frames, so k = 25 puts the same source picture at another place in that cycle and it is compressed differently. On Dolphins the two copies differ by 1.16 levels of 255 on average, with 0.008% of pixels off by more than 8. The base detector's boxes move by a median 0.19 pixels, 0.61 at the 90th percentile, 1.25% by more than 5; 23% of sampled seconds gain or lose at least one detected person.

**What this means.** The source pixels are identical in every shifted film, so there is nothing in them for a sound build to react to. Ten of 22 Dolphins plays depend on differences nobody can see.

**Last control.** Q and S at k = 50, which realigns the copy's cycle too. Saved matches are 22 and 14, 36 in all.
- At least 32: the shift does no harm by itself; the drops are sensitivity to sampling and compression noise.
- 24 or fewer: something is tied to the start of the film or to absolute time. Find it before any change.
- Between: unresolved, say so.

After it, k = 1 on all four films as development data. shift.py's allowed list gains 50. k = 3 and k = 4 remain held out.
