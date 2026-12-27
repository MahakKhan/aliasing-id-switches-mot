# 11. Three extra checks: results

Done on 2026-12-28 with saved detections; no detector was run. The plan is in PLAN.md and was written before these results, but after all earlier results were known.

| Question | Result |
|---|---|
| **A. Does shift averaging also help OC-SORT and BoT-SORT on MOT17?** | **Yes: 10.7% fewer ID switches at equal recall (95% interval 5.5 to 15.7%, p = 0.031), 6 of 7 videos.** OC-SORT 15.7% (clear), BoT-SORT 5.7% (not clear, p = 0.094) |
| Is it better than light averaging with these two trackers? | Not clear: 2.6% (p = 0.33). Light averaging alone gives 8.6% |
| **B. Do the regression results change with looser box matching (0.3 instead of 0.5)?** | **DanceTrack main result holds: odds ratio 1.24 before, 1.30 and 1.24 now** |
| MOT17, box sensitivity | Not robust: 1.13 falls to 1.04 and 1.03 |
| MOT17, score sensitivity in the main model | 0.89 before, 0.92 with looser predictors, 0.82 when ID switches are also counted at 0.3 (interval then below 1) |
| MOT17, missed frames up to the match (check B) | Still clear but weaker: 1.60 falls to 1.36 |
| **C. Which main results survive correction for nine tests (Holm)?** | **All three DanceTrack results (p at most 0.009). No MOT17 result: with seven videos this is not possible, whatever the effect** |
| Secondary results below 0.05 | 92 of 101 remain after Benjamini-Hochberg |

## Checks of the calculations
- The same tracking code gives exactly the saved SORT and ByteTrack numbers of steps 3 and 4 in all 112 runs.
- With an overlap of 0.5, the regression code gives the published odds ratios on both datasets.
- The main tracker comparison was recalculated with separate code (verifyA.py): same result. Leaving out any one video gives -9.0 to -12.5%.
- Looser-matching predictors were rebuilt separately for 12 random cases of one video (verifyB.py): no difference.

## Files
- overall.csv, detail.csv, sweep.csv: part A
- labels_mot17.csv, labels_dance.csv: part B
- holm_main.csv, bh_secondary.csv: part C
