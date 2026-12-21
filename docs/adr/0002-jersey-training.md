# 0002 Separate jersey training from attribution

Accepted for research on 21 December 2026. No replacement reader approved.

## Evidence

The [downloaded readers](../../eval/film-first-refs/next-evidence/six-models/results.md) either discarded useful observations or failed to read #42. The [local training trial](../../eval/film-first-refs/next-evidence/number-transfer/results.md) reduced false calls at a substantial cost in recall.

## Decision

Keep the reviewed cases and scoring rules separate from model fitting. Each feature reader returns an aligned matrix and a boolean kit mask per game. Preserve proposal order and pin feature and weak-label files by digest. Fit on one game and predict the other, then reverse. A replacement estimator supplies a target score per row. Refit and test both directions whenever the feature representation changes. Scores from different readers need separate calibration.

## Consequences

The scorer can compare different readers without changing who qualifies as #42. Ineligible kit always blocks a positive. A positive patch alone cannot name a player at an event. Unclear ownership stays unknown. Keep weights, footage and private reviews local. Require an independent game, absent-player negatives, explicit licence checks and a measured full-game run before considering deployment. Maccabi #35 needs its own evidence and opponent-kit veto.
