# Exp-277: finish cleanly when no throw qualifies

Stage 100 crashes when its schedule is empty (Exp-266, Exp-276). Stages 100 to 104 work only on the throws stage 100 schedules, so with none of them there is no turnover candidate from those routes. This opt-in entry skips them in that case, keeps the drive route (105 to 107), and writes the same candidate file. When any throw is scheduled it runs the pinned code path. No threshold, rule or pinned file changes.

- Written after the 22 November crash and before seeing any answer for that game. Known from that run: 11 throw leads, none scheduled, and no drive ruling.
- Check first on the saved crash folder: an empty schedule must be recognised and give a valid packet.
- Then one patched run on 22 November. It is reported as a patched figure, not as the locked version's test, which failed.
