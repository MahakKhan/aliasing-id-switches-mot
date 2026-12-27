# 09. BlurPool pilot: results

Run on Kaggle (2 x T4) on 2026-12-27. Two YOLOX-S models, plain and BlurPool (1-2-1 filter), trained in the same way: 8 epochs, 16,752 steps, 8,376 DanceTrack training images. Tested on 25 DanceTrack validation videos. **One training run per model: a pilot, not proof.** The plan is in PLAN.md and was written before training.

| Question | Result |
|---|---|
| Check 1: score spread over shifts falls by at least 10% | Yes: 19.8% lower, 21 of 25 videos |
| Check 2: AP50 at most 3 points lower | Yes: 91.1 for both |
| **Main: ID switches, single pass, equal recall, SORT and ByteTrack** | **11.2% fewer (95% interval 5.6 to 17.1%, p < 0.001), 18 of 25 videos** |
| OC-SORT | 13.6% fewer (p = 0.005) |
| Both models averaged over 8 shifts | 3.8% fewer (p = 0.11), not clear |
| Averaging still helps | plain 13.3%, BlurPool 11.8%, difference not clear (p = 0.60) |

## Files
- overall.csv, ap.csv, reaction.csv, sweep.csv: from the Kaggle run
- detail.csv, blurpool.png: made again from sweep.csv with cell 10 of the notebook. The summary equals the one from Kaggle.
- The trained models and raw detections are not in this folder.
