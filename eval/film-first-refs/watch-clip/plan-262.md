# Exp-262: weigh all evidence together

Saved evidence only. Shots: number of phases (1 to 4) crediting the shot, and the mean judge score over the k = 2, 3 and 4 looks. Rebounds: phase count, first looks at k = 3 and 4, second looks at k = 1, 3 and 4. Evidence = a * votes + b * logit(mean judge score); credited above 0 after subtracting c. (a, b, c) come from a small grid, chosen on three games by fewest wrong events, then applied to the fourth, in rotation. Fouled-shot rule on. Shot detail: majority of phases first, judge at k = 3 and 4 for gaps. Turnovers, steals, blocks and assists: phase pool.

Pass: rotated ten-stat score above 6.50 (best so far). The original phase is not used as evidence.
