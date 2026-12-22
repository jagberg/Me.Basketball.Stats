# Exp-244 addendum · control at k = 5

Written 22 December 2026 after the k = 2 result and before any k = 5 run.

**k = 2 result.** 49 of 81 matched (4 of those with a wrong detail), 3 extras, stats 3.75. By the fixed reading rule the build is not phase-stable.

**Doubt.** The drop could come from the test instead of the sampling phase: a changed start, keyframe positions, or stages tied to absolute time.

**Control.** Repeat the first coded frame five times. The first pass takes every fifth frame, so it sees the same pictures as the original, 0.2 s later. Everything the shift tool changes is still changed. N and Q, the two largest drops, pinned build, scored at k = 5.

**Reading, fixed now.** Saved matches are N 25 and Q 22 of 48 in total.
- At least 43 of 48 matched: the test is sound, and the k = 2 drop is the sampling phase.
- 30 or fewer: something other than the sampling phase causes most of the drop, and the k = 2 number must not be read as brittleness to phase.
- Between: both contribute; find the stage before changing anything.

k = 3 and k = 4 remain held out.

shift.py refused k = 5 on the first launch, before any film was made. Its allowed list now includes 5; nothing else in it changed.
