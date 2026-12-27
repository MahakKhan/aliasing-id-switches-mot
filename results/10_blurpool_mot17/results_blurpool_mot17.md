# 10. BlurPool on MOT17: results

Run on Kaggle (2 x T4) on 2026-12-28. The two YOLOX-S models from step 9, plain and BlurPool, unchanged and trained on DanceTrack only. Tested on all 5,316 frames of the seven MOT17 training videos. **One training run per model and seven videos: a pilot, not proof.** The plan is in PLAN.md and was written before any detection was run.

| Question | Result |
|---|---|
| Check 1: score spread over shifts falls by at least 10% | Yes: 14.9% lower, 6 of 7 videos |
| Check 2: AP50 at most 3 points lower | Yes: 46.9 against 47.1 |
| **Main: ID switches, single pass, equal recall, SORT and ByteTrack** | **Not clear: +3.3% (95% interval -9.3 to 18.0%, p = 0.70), fewer in 4 of 7 videos** |
| OC-SORT | -0.5% (p = 1.0), not clear |
| Both models averaged over 8 shifts | +18.1% (95% interval 2.3 to 33.5%, p = 0.11): interval and test disagree |
| Plain: average of 8 against single pass | 22.9% fewer (95% interval 15.6 to 33.4%, p = 0.016), 7 of 7 videos |
| BlurPool: average of 8 against single pass | 9.2% fewer (p = 0.14), not clear |

The 11.2% reduction found on DanceTrack is not confirmed on MOT17. This does not show that there is no effect. The main result depends strongly on MOT17-04: without that video it is -17.9% (p = 0.13).

Both models find few people here (AP50 about 47, recall about 30%), because they were trained on dancers.

## Files
- overall.csv: main and secondary comparisons
- detail.csv: the same per tracker
- ap.csv: detection accuracy; reaction.csv: reaction to shifts per video
- sweep.csv: every tracker, video and threshold
- blurpool_mot17.png: chart
- The saved detections (dets_*.npz) are in the raw data folder.
