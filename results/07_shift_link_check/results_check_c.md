# Check C on DanceTrack: result (2026-12-26)

25 videos, 320,907 matches, 4,454 ID switches (3,799 after a gap), YOLOX-S/M with SORT and ByteTrack. Plan: PLAN.md, written before the run.

| Test | Odds ratio per SD | 95% CI | Videos above 1 | p |
|---|---|---|---|---|
| **MAIN: score sensitivity before the gap** | **1.24** | 1.16 to 1.35 | 23/25 | < 0.0001 |
| OC-SORT and BoT-SORT | 1.21 | 1.12 to 1.30 | 23/25 | < 0.0001 |
| Light sensitivity instead of shift | 1.16 | 1.08 to 1.27 | 21/25 | 0.0001 |
| Both together: shift | 1.25 | 1.16 to 1.34 | 22/25 | < 0.0001 |
| Both together: light | 1.00 | 0.93 to 1.06 | 14/25 | 0.88 |
| Box sensitivity before the gap | 1.13 | 0.99 to 1.34 | 16/25 | 0.13 |
| A: score sensitivity up to the match, misses not controlled | 1.01 | 0.93 to 1.09 | 17/25 | 0.87 |
| B: score sensitivity up to the match, misses controlled | 1.00 | 0.95 to 1.06 | 15/25 | 0.94 |

Exploratory (chosen after seeing the main result)

| Test | Odds ratio per SD | 95% CI | Videos above 1 | p |
|---|---|---|---|---|
| Main test + cubic score + score in the last frame | 1.12 | 1.06 to 1.19 | 19/25 | 0.0007 |
| Outcome: person is lost | 1.25 | 1.19 to 1.33 | 25/25 | < 0.0001 |
| Outcome: person is lost, + last frame | 1.12 | 1.06 to 1.18 | 19/25 | 0.0004 |
| Switch, only among people who were lost | 1.00 | 0.85 to 1.16 | 15/25 | 0.99 |

Checks: switch counts equal notebook 06 in all 200 runs; predictors rebuilt by hand (40 rows) equal; scipy fit equal to 1e-6;
simulated true OR 1.00 / 1.10 / 1.21 recovered as 0.99 / 1.09 / 1.19 (significant in 2% / 82% / 100%); leaving one video out 1.21 to 1.26.
Change from MOT17: no visibility labels, so occlusion is estimated from the labelled boxes.
