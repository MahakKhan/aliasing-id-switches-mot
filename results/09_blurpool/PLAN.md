# 09. BlurPool, small version (written 2026-12-26, before any training)
**Question.** Does an anti-aliased detector react less to small shifts, and does it then cause fewer ID switches?

**Two models, one difference.** Both start from the COCO weights of YOLOX-S and are trained on the same images, in the same order, with the same random changes, steps and settings.
- *Plain:* YOLOX-S as published.
- *BlurPool:* every layer that halves the resolution (the input layer, four in the backbone, two in the neck) first computes at full resolution, then blurs with a small fixed filter (1-2-1), then keeps every second pixel (Zhang 2019).

**Training.** DanceTrack training set, 40 videos, every 5th frame (about 8,400 images), at most 8 epochs, 864x1472. A self-test measures the speed first. The number of epochs is then lowered, equally for both models, so that training takes at most 3.5 hours. This is decided before any result. The weights after the last step are used (moving average). No choice is made on the test videos.

**Fading in the blur.** A check with untrained BlurPool (YOLOX-M, 2 images) showed that sudden blur breaks the trained network: 6 of 16 people were still found with the 1-2-1 filter, none with the stronger 1-4-6-4-1 filter. So we use 1-2-1 and raise its strength from 0 to full over the first 30% of the steps. The last 70% run with full blur.

**Test.** First 500 frames of the 25 validation videos (no overlap with training), as in notebook 06. Eight shifts per frame: pass 0 is the single pass, all eight give the average.

**Fixed before looking at results**
1. *Did BlurPool do its job?* Score spread over the eight shifts, BlurPool vs plain, per video. It must fall by at least 10%. If not, this BlurPool design does not remove the shift sensitivity, and the ID switch result says nothing about aliasing.
2. *Main comparison:* ID switches of the single pass, BlurPool vs plain at equal recall (plain threshold moved to match BlurPool at 0.6), mean of SORT and ByteTrack, sign-flip test over 25 videos.
   If AP50 of the BlurPool model is more than 3 points lower, it is a weaker detector, and the comparison of ID switches cannot be read as an effect of aliasing alone.
3. *Secondary:* does shift averaging still help the BlurPool model as much? If aliasing is the route, its gain should shrink. Also OC-SORT, AP50/AP75, and the reverse matching.

**Limits, known in advance.** One training run per model. The p value covers differences between videos, not luck in training, so this is a pilot and not a finding for the paper. The COCO weights were learned without blur, so the BlurPool model has more to relearn in a short training. The paper version needs three runs per model.
