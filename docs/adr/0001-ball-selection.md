# 0001 Keep temporal ball selection

Accepted for the existing pipeline on 21 December 2026.

## Evidence

The existing path located 348 of 400 reviewed centres within 12 pixels with two wrong and 50 missing. The strongest individual challenger located 246 with 63 wrong. Two-family agreement on missing points reached 351 with three wrong. The extra detections changed zero of 227 first-control decisions. See the [six-model comparison](../../eval/film-first-refs/next-evidence/six-models/results.md).

## Decision

Keep temporal selection and leave the four challengers outside normal inference. A proposed replacement must be evaluated on the same frame addresses, counting wrong and missing observations separately. Check downstream recipient and loose-ball decisions, preserve all 24 protected shot outcomes and classes, and measure end-to-end time locally before release.

## Consequences

Additional detector calls currently buy no demonstrated attribution gain. Revisit when a new detector helps on sparse or occluded plays without introducing wrong credits. A fixed proposal schedule cannot measure new-play recall, so also evaluate independently sampled play windows.
