# 11. Three extra checks without new detections (written 2026-12-28, before any of these results was computed)
All three use detections saved in steps 2, 4 and 6. No detector is run.

## A. Two more trackers on MOT17
OC-SORT and BoT-SORT (without appearance features), same code and settings as on DanceTrack (step 6), on all seven MOT17 videos. Detectors YOLOX-S and YOLOX-M. Versions: single pass, average of 8 shifts, average of 8 light changes, average of 8 noise patterns. Same 11 thresholds, equal-recall matching and distractor rule as in steps 3 and 4. BoT-SORT needs the camera motion between frames, computed from the images as in step 6.
- **Main comparison:** average of 8 shifts vs single pass at equal recall (single threshold moved to match), mean over the 4 pairs (2 detectors x OC-SORT, BoT-SORT), exact sign-flip test over 7 videos.
- **Secondary:** shift vs light, light vs single, shift vs noise, each tracker alone, all four trackers, reverse matching.
- **Reading:** interval below 0 = the gain is not limited to SORT and ByteTrack. Interval includes 0 = not clear.
- **Check:** the same code must give exactly the saved SORT and ByteTrack numbers of steps 3 and 4.

## B. Looser box matching (label errors)
When the camera shakes, a labelled box can lag behind the person, so a correct detection overlaps it by less than 0.5 and counts as missed. All predictors of the regression are measured again with a smallest overlap of 0.3 instead of 0.5.
- **B1:** predictors at 0.3, ID switches counted as before (0.5).
- **B2:** predictors at 0.3 and ID switches also counted at 0.3.
- Run for the main model and checks A, B, C on MOT17, and for check C on DanceTrack (SORT and ByteTrack).
- **Reading:** a conclusion is robust if the odds ratio stays on the same side of 1 and its 95% interval still excludes 1 (or still includes 1, where it did before). Every change is reported.
- **Check:** with 0.5 the code must reproduce the published odds ratios.

## C. Correction for many comparisons
The p-values of the earlier steps were already known when this was written. Only the method is fixed here.
- **C1, planned main tests:** Holm correction over all main tests of the project together: MOT17 average vs single; MOT17 shift vs light; the two sensitivities in the MOT17 regression; DanceTrack shift vs light; DanceTrack check C; BlurPool on DanceTrack; BlurPool on MOT17; and the new main comparison of part A.
- **C2, secondary comparisons:** Benjamini-Hochberg (false discovery rate 5%), separately for the comparisons of averages, the BlurPool comparisons and the regressions, over all secondary p-values in the saved result tables.
- **Known in advance:** with 7 videos the smallest possible p is 0.0156. In a family of 9 tests such a result cannot reach 0.05 after Holm, however large the effect. This is a limit of the data, not evidence against the effect.
