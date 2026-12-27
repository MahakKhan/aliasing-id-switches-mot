# 07. Check C on DanceTrack: plan, written before any result was seen (2026-12-26)

Question: does the shift sensitivity of a person's score, measured BEFORE the person is lost, predict an ID switch?

Rows: every time a labelled person who already had a track is matched again (single pass, threshold 0.6). y = 1 if the track ID changed.
Predictors: averages over the 10 frames ending at the last frame the person was tracked. Same model as check C on MOT17:
score_sens, box_sens, occ, docc, crowd, logh, speed, nobox, seen, seen^2, missed. Nothing is dropped.
Logistic regression inside each video (ridge 1, own baseline per detector and tracker); the video coefficients are averaged.

One change: DanceTrack has no visibility labels. occ = largest share of the person's box covered by one box standing nearer
(lower bottom edge); docc = its frame-to-frame change.

MAIN TEST: score_sens, YOLOX-S/M with SORT and ByteTrack (the 4 pairs of MOT17), two-sided sign-flip test over the 25 videos.
Supported if odds ratio > 1 and p < 0.05. One test, no correction.

Secondary, uncorrected: box_sens; versions A and B; OC-SORT and BoT-SORT; each pair alone; and whether the effect is special to
shifts: the same model with the score's sensitivity to LIGHT changes instead of shifts, and with both together.
