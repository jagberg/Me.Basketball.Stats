# Exp-243 · A third unseen missed game, to test the cutoff

Claude Code, 22 December 2026. Written and hashed before any analysis code decoded this film.

**Question.** In Exp-242 both unseen games linked nobody, so the 0.5 cutoff was never used. On 17 September 2026 v Cartel 2.0, does it still refuse the wrong person if the link step follows someone?

**Build.** `presence/launch.py` exactly as frozen in `presence/frozen.sha256`. Original camera file, repackaged from MKV to MP4 without re-encoding. If intake refuses it for a trailing timestamp, use the same lossless trim as 23 July and say so. One run.

**Pass.** Exit 0, nothing credited, player not confirmed.

**Counts as a test of the cutoff only if** at least 100 seconds are linked. Fewer is reported as a pass that did not test it.

**If it confirms a player.** Hash the outputs, then check on film who was followed. His absence rests on the folder name, so film decides.
