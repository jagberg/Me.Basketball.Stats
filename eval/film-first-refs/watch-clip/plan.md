# Exp-246 · Let a local vision-language model watch each possible shot

Claude Code, 22 December 2026. Written before any clip was scored.

**Why.** Exp-245 failed at deciding whose shot it was, but its loose list of moments covers 23 of 24 true shots at k = 1 (66 moments on Dolphins, 99 on Spars). No vision-language model has been tried in this project. It needs no training on these games, so it cannot learn their frames.

**Doubt, stated first.** Published tests put such models low on fine sports actions (ActionAtlas, best 45.5% on multiple choice in 2024). The question here is narrower: one marked player, one short clip, did he shoot.

**Model.** Qwen3.5-9B, 4-bit MLX build, Apache-2.0, revision 8b2b98c0. Runs on the Mac, offline once downloaded. mlx-vlm 0.8.2, MIT, in its own environment outside the app.

**Input.** The film shifted by one frame. For each of the 165 moments: ten pictures, 0.2 s apart, from 1.0 s before to 0.8 s after the guessed release, cropped from the 1080p film around #42, with a yellow triangle above him in every picture. The triangle comes from the build's own tracking.

**Question, fixed.** Three choices: the marked player shoots, someone else shoots, or nobody shoots. The answer is the likeliest of the three letters, no cut-off to tune. One prompt, one pass. Reference labels are used only for scoring.

**Reading, fixed now** (joined with the build's own credits, 24 true shots, the build alone finds 15):
- Pass: at least 19 found with at most 2 extras. Then run k = 2, then the Maccabi route.
- Fail: fewer than 17 found, or more than 4 extras.
- Also reported whatever happens: how well the score for "marked player shoots" ranks true shots above the rest. If the ranking is strong and only the choice is poor, one follow-up with the cut-off learned on the other game is allowed.

No score changes. k = 3 and 4, the 24 September film and the sealed game stay untouched.
