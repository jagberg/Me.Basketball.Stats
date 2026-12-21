# Transferring a Ruzzty jersey reader between games

21 December 2026 · Offline development experiment · [Plan](plan.md) · [All results](expected.txt)

**Keep the challenger experimental.** On readable patches, ExtraTrees at 0.80 removed 35 false #42 calls but recovered 54 of 119 positives, down from 75. It recovered only 17 of 119 at the primary 0.95 threshold. These are patch counts. One player can appear repeatedly.

We trained on automatic links from Spars (458 positive, 1,116 negative) to predict Dolphins, then reversed direction (199 positive, 1,273 negative). Only the scoring script reads the two previously reviewed sets. Both sets informed earlier experiments. Game separation prevents fitting on the evaluation game, but this remains a familiar development comparison.

| Reader | Spars correct / false / unclear calls | Dolphins correct / false / unclear calls |
|---|---:|---:|
| Existing CNN ≥0.95 | 47 / 1 / 3 | 28 / 34 / 8 |
| Logistic regression on digit scores ≥0.95 | 0 / 0 / 0 | 2 / 0 / 0 |
| ExtraTrees on digit scores ≥0.95 | 28 / 0 / 0 | 5 / 0 / 0 |
| ExtraTrees on digit scores ≥0.80 | 42 / 0 / 0 | 12 / 0 / 0 |
| Logistic regression with added shirt strokes ≥0.80 | 47 / 20 / 7 | 22 / 50 / 21 |

Spars had 78 readable targets, 307 alternatives and 143 unclear patches. Dolphins had 41, 346 and 141. The existing reader called #42 on 20 of 34 explicitly labelled Dolphins #15 examples in the second set. ExtraTrees on digits at 0.80 called none. Its readable precision was 54/54, recall 54/119, false calls 0/653 and abstention 1,002/1,056. This sensitivity result was selected after comparison. No independent accuracy claim follows from zero observed errors. Adding shirt strokes increased mistakes for the linear model and left trees nearly silent. Neither qualified for promotion.

## Replay

Use the private development checkout with numbers194, digits196, read-42 and digit-pairs assets present. The public snapshot omits those assets. Python 3.12 and scikit-learn 1.8.0 ran both feature sets, both directions and both estimators in 7.73 s with 878 MB peak RSS on M1 Max. This excludes original extraction and training the synthetic digit network.

```bash
t=eval/film-first-refs/next-evidence/number-transfer
.venv/bin/python -I -B "$t/evaluate.py" | diff -u "$t/expected.txt" -
```

Game 0 is Spars and game 1 is Dolphins. Rows beginning with both require agreement with the existing CNN. The last column counts explicitly labelled 15s among false calls. The first review did not record individual alternative numbers. Future readers should replay these exact examples and separately check unfamiliar games, including games without #42, before changing any player credit.
