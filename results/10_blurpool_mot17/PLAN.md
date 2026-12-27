# 10. BlurPool on MOT17 (written 2026-12-28, before any detection was run)
**Question.** Does the BlurPool result from DanceTrack (step 9) also hold on street videos?

**Detectors.** The two YOLOX-S models trained in step 9, unchanged: plain and BlurPool (1-2-1). They were trained on DanceTrack only. Nothing is trained or tuned on MOT17.

**Test.** The seven MOT17 training videos, all 5,316 frames. Eight shifts per frame as in steps 2 and 9: pass 0 is the single pass, all eight give the average. Metrics and the rule for distractors are the same as in steps 2 to 4.

**Fixed before looking at results**
1. *Did BlurPool do its job here?* Score spread over the eight shifts, BlurPool vs plain. It must fall by at least 10%.
2. *Equal quality?* AP50 of BlurPool at most 3 points lower than plain. If not, ID switches cannot be read as an effect of aliasing alone.
3. *Main comparison:* ID switches of the single pass, BlurPool vs plain at equal recall (plain threshold moved to match BlurPool at 0.6), mean of SORT and ByteTrack, exact sign-flip test over 7 videos.
4. *Secondary:* average of 8 shifts, OC-SORT, reverse matching, AP75.

**How the result will be read**
- 95% interval below 0 and checks 1 and 2 passed: the DanceTrack result also appears on MOT17 (still a pilot).
- Interval includes 0: not clear. This is not evidence that there is no effect.
- Interval above 0: the result does not carry over to MOT17.
- The result is reported whatever it is.

**Limits, known in advance.** One training run per model. Seven videos: the smallest possible p value is 0.016, and only a large effect can be shown. The detectors learned from dancers indoors, so they may detect poorly on streets.
