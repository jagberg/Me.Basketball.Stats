# Ruzzty all-player shooting pilot

An offline pilot on a 1080p Ruzzty development game tested whether detections near either basket could support shooting stats for the other players. The scan used cached object detections, then checked the original video at 25 fps for ball passage near the rim. Nomination used no player identity or reference totals. The box score was used separately to confirm that seven players had recorded participation and that the team totals reconciled.

| Check | Pilot game | Previously reviewed comparison game |
|---|---:|---:|
| Candidate rim windows | 173 | 451 |
| Colour and net passage hints | 0 | 20 |
| Within one second of previously reviewed shot times | Unknown | 11/12 |
| Cropped detector windows with a nearby ball and rim | 0/12 sampled candidates | 2/2 known makes |
| Credited plays from this pilot | 0 | 0 |

The candidate windows in the pilot game have no independent film labels. The comparison game's twelve reviewed shots refer to one player. The two cropped control windows were centred on known makes. These samples establish that the crop detector can see the expected signal on those control clips. They cannot measure full-game precision or distinguish bad nomination from missed ball detections in the pilot. No shooter, team or result was assigned to any pilot candidate.

A separate absence test on the pilot game reported false player links at 263 one-second samples in the native video and 136 in a version downscaled to 720p and re-encoded. Both workers then failed at an empty release-scan schedule. Those link counts measure internal identity errors. The runs produced no final reports for scoring play credits.

For the next check, review a continuous development segment for makes, misses and nearby non-shots before looking at the predictions. Score window coverage, ball visibility and outcome separately. Once shot evidence is reliable, evaluate team and shooter association. Leave unreadable jersey identities unknown.

This note records the experimental findings. The code, clips, box score and per-window artifacts were kept in the local research folder. The production pipeline was unchanged.
