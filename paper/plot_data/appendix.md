## Appendix: full results

These tables hold the complete results behind the figures. S and M stand for YOLOX-S and YOLOX-M. Video numbers refer to MOT17.

**Table A1. Shift sensitivity by person size.** Jitter in % of height, flip rate in %. Heights in network pixels.

| Detector | Shifts | Height | People | Centre jitter | Size jitter | Flip rate | Score spread |
|---|---|---|---|---|---|---|---|
| S | ¼ px | below 64 | 192 | 2.44 | 4.20 | 5.09 | 0.074 |
| S | ¼ px | 64-128 | 524 | 1.52 | 2.98 | 2.10 | 0.048 |
| S | ¼ px | 128-256 | 518 | 0.88 | 1.78 | 1.03 | 0.023 |
| S | ¼ px | above 256 | 212 | 0.69 | 1.36 | 0.05 | 0.021 |
| S | ¼ px | all | 1446 | 1.29 | 2.48 | 1.81 | 0.038 |
| S | whole px | below 64 | 191 | 2.33 | 4.12 | 4.86 | 0.071 |
| S | whole px | 64-128 | 523 | 1.48 | 2.90 | 1.96 | 0.046 |
| S | whole px | 128-256 | 519 | 0.88 | 1.78 | 1.13 | 0.023 |
| S | whole px | above 256 | 212 | 0.69 | 1.37 | 0.06 | 0.021 |
| S | whole px | all | 1445 | 1.26 | 2.44 | 1.76 | 0.037 |
| M | ¼ px | below 64 | 182 | 1.78 | 3.24 | 3.76 | 0.054 |
| M | ¼ px | 64-128 | 535 | 1.16 | 2.23 | 1.80 | 0.040 |
| M | ¼ px | 128-256 | 525 | 0.72 | 1.43 | 0.62 | 0.022 |
| M | ¼ px | above 256 | 215 | 0.41 | 0.90 | 0.21 | 0.009 |
| M | ¼ px | all | 1457 | 0.97 | 1.87 | 1.38 | 0.031 |
| M | whole px | below 64 | 183 | 1.74 | 3.21 | 4.17 | 0.051 |
| M | whole px | 64-128 | 536 | 1.14 | 2.18 | 1.95 | 0.039 |
| M | whole px | 128-256 | 525 | 0.71 | 1.42 | 0.58 | 0.022 |
| M | whole px | above 256 | 215 | 0.42 | 0.91 | 0.19 | 0.009 |
| M | whole px | all | 1459 | 0.96 | 1.85 | 1.48 | 0.030 |

**Table A2. ID switches with jitter added to perfect boxes.** Mean of three random draws; columns are multiples of the measured jitter.

| Detector | Tracker | Errors | 0 | 0.5 | 1 | 2 | 4 |
|---|---|---|---|---|---|---|---|
| S | SORT | Measured | 316.0 | 329.3 | 348.7 | 467.7 | 855.7 |
| S | SORT | Measured, with misses | 316.0 | 331.0 | 357.0 | 484.0 | 840.3 |
| S | SORT | Gaussian | 316.0 | 319.7 | 345.0 | 487.7 | 1300.0 |
| S | ByteTrack | Measured | 339.0 | 347.7 | 385.0 | 509.0 | 862.3 |
| S | ByteTrack | Measured, with misses | 339.0 | 352.7 | 390.0 | 535.3 | 902.7 |
| S | ByteTrack | Gaussian | 339.0 | 342.3 | 383.7 | 643.7 | 1448.0 |
| M | SORT | Measured | 316.0 | 324.7 | 340.7 | 410.3 | 640.0 |
| M | SORT | Measured, with misses | 316.0 | 323.3 | 343.3 | 420.0 | 650.3 |
| M | SORT | Gaussian | 316.0 | 318.0 | 329.3 | 421.7 | 849.3 |
| M | ByteTrack | Measured | 339.0 | 348.0 | 377.0 | 460.0 | 643.7 |
| M | ByteTrack | Measured, with misses | 339.0 | 346.7 | 379.3 | 456.7 | 727.3 |
| M | ByteTrack | Gaussian | 339.0 | 342.3 | 367.3 | 525.7 | 1135.7 |

**Table A3. IDF1 / AssA with jitter added to perfect boxes.** Same runs as Table A2, in %.

| Detector | Tracker | Errors | 0 | 0.5 | 1 | 2 | 4 |
|---|---|---|---|---|---|---|---|
| S | SORT | Measured | 86.7 / 81.0 | 86.0 / 79.5 | 85.5 / 77.4 | 82.6 / 71.1 | 68.8 / 53.5 |
| S | SORT | Measured, with misses | 86.7 / 81.0 | 84.8 / 77.6 | 82.7 / 73.5 | 77.3 / 64.9 | 64.8 / 49.9 |
| S | SORT | Gaussian | 86.7 / 81.0 | 86.2 / 79.7 | 85.5 / 76.7 | 82.2 / 69.1 | 70.4 / 53.1 |
| S | ByteTrack | Measured | 86.2 / 78.7 | 85.9 / 77.5 | 85.3 / 75.3 | 83.1 / 69.6 | 74.4 / 56.8 |
| S | ByteTrack | Measured, with misses | 86.2 / 78.7 | 84.7 / 76.0 | 83.5 / 72.9 | 80.3 / 66.5 | 70.1 / 52.3 |
| S | ByteTrack | Gaussian | 86.2 / 78.7 | 86.2 / 77.8 | 85.9 / 75.3 | 83.8 / 68.6 | 76.3 / 55.2 |
| M | SORT | Measured | 86.7 / 81.0 | 86.5 / 80.2 | 86.0 / 78.6 | 83.4 / 73.3 | 75.9 / 61.6 |
| M | SORT | Measured, with misses | 86.7 / 81.0 | 85.4 / 78.6 | 84.0 / 75.7 | 79.6 / 68.2 | 71.1 / 56.8 |
| M | SORT | Gaussian | 86.7 / 81.0 | 86.4 / 80.2 | 85.8 / 77.8 | 83.9 / 72.0 | 77.4 / 60.5 |
| M | ByteTrack | Measured | 86.2 / 78.7 | 86.1 / 78.0 | 85.5 / 76.3 | 83.4 / 71.4 | 77.3 / 60.9 |
| M | ByteTrack | Measured, with misses | 86.2 / 78.7 | 85.3 / 76.8 | 84.4 / 74.6 | 81.3 / 68.5 | 73.7 / 57.5 |
| M | ByteTrack | Gaussian | 86.2 / 78.7 | 86.1 / 78.0 | 86.0 / 76.0 | 84.3 / 70.5 | 79.4 / 59.5 |

**Table A4. Independent and position-locked jitter on perfect boxes.** Mean of five draws. Without jitter: 316 ID switches for SORT, 339 for ByteTrack.

| Detector | Tracker | Jitter | Size | ID switches | Change, % (95% interval) | Videos up | p | IDF1 change |
|---|---|---|---|---|---|---|---|---|
| S | SORT | Independent | 1× | 344.2 | +8.9 (+2.0 to +15.2) | 5/7 | 0.094 | −0.98 |
| S | SORT | Independent | 2× | 450.4 | +42.5 (+19.8 to +74.0) | 6/7 | 0.031 | −4.45 |
| S | SORT | Locked, x | 1× | 349.4 | +10.6 (+4.8 to +18.4) | 6/7 | 0.031 | −0.96 |
| S | SORT | Locked, x | 2× | 506.0 | +60.1 (+37.6 to +94.7) | 7/7 | 0.016 | −4.38 |
| S | SORT | Locked, x and y | 1× | 340.0 | +7.6 (+1.7 to +13.9) | 6/7 | 0.047 | −0.90 |
| S | SORT | Locked, x and y | 2× | 480.0 | +51.9 (+29.8 to +90.0) | 7/7 | 0.016 | −4.03 |
| S | ByteTrack | Independent | 1× | 386.6 | +14.0 (+9.8 to +20.2) | 7/7 | 0.016 | −1.16 |
| S | ByteTrack | Independent | 2× | 496.2 | +46.4 (+29.5 to +66.3) | 7/7 | 0.016 | −3.69 |
| S | ByteTrack | Locked, x | 1× | 387.2 | +14.2 (+5.4 to +25.4) | 5/7 | 0.062 | −0.40 |
| S | ByteTrack | Locked, x | 2× | 496.6 | +46.5 (+26.0 to +73.5) | 7/7 | 0.016 | −2.25 |
| S | ByteTrack | Locked, x and y | 1× | 373.4 | +10.1 (+6.2 to +14.5) | 6/7 | 0.031 | −0.54 |
| S | ByteTrack | Locked, x and y | 2× | 453.8 | +33.9 (+20.7 to +49.5) | 7/7 | 0.016 | −2.53 |
| M | SORT | Independent | 1× | 333.8 | +5.6 (+0.6 to +10.7) | 5/7 | 0.094 | −0.70 |
| M | SORT | Independent | 2× | 392.4 | +24.2 (+12.4 to +39.3) | 7/7 | 0.016 | −3.39 |
| M | SORT | Locked, x | 1× | 336.8 | +6.6 (+1.9 to +11.8) | 6/7 | 0.031 | −0.78 |
| M | SORT | Locked, x | 2× | 424.8 | +34.4 (+14.1 to +60.8) | 7/7 | 0.016 | −3.14 |
| M | SORT | Locked, x and y | 1× | 329.2 | +4.2 (+0.2 to +9.5) | 5/7 | 0.156 | −0.60 |
| M | SORT | Locked, x and y | 2× | 399.2 | +26.3 (+13.4 to +46.1) | 7/7 | 0.016 | −2.95 |
| M | ByteTrack | Independent | 1× | 368.0 | +8.6 (+5.7 to +11.1) | 6/7 | 0.031 | −0.45 |
| M | ByteTrack | Independent | 2× | 445.4 | +31.4 (+20.5 to +45.9) | 7/7 | 0.016 | −2.80 |
| M | ByteTrack | Locked, x | 1× | 375.0 | +10.6 (+2.4 to +16.6) | 6/7 | 0.047 | −0.49 |
| M | ByteTrack | Locked, x | 2× | 432.0 | +27.4 (+10.2 to +43.6) | 7/7 | 0.016 | −1.99 |
| M | ByteTrack | Locked, x and y | 1× | 365.0 | +7.7 (+2.3 to +10.8) | 6/7 | 0.062 | −0.33 |
| M | ByteTrack | Locked, x and y | 2× | 413.8 | +22.1 (+14.4 to +32.0) | 7/7 | 0.016 | −1.90 |

**Table A5. Change in ID switches per video at the measured jitter size.** Mean of five draws.

| Detector | Tracker | Jitter | 02 | 04 | 05 | 09 | 10 | 11 | 13 |
|---|---|---|---|---|---|---|---|---|---|
| S | SORT | Independent | +3.8 | +2.0 | 0.0 | −1.4 | +12.4 | +1.0 | +10.4 |
| S | SORT | Locked, x | +3.8 | +1.8 | +1.8 | −0.6 | +11.4 | +2.4 | +12.8 |
| S | SORT | Locked, x and y | +2.0 | +1.6 | −0.2 | +0.2 | +10.2 | +0.4 | +9.8 |
| S | ByteTrack | Independent | +13.2 | +5.4 | +4.6 | +1.4 | +9.0 | +4.2 | +9.8 |
| S | ByteTrack | Locked, x | +9.4 | 0.0 | +3.2 | +3.2 | +11.0 | −0.4 | +21.8 |
| S | ByteTrack | Locked, x and y | +4.8 | 0.0 | +3.0 | +3.4 | +11.0 | +1.8 | +10.4 |
| M | SORT | Independent | +1.0 | +1.8 | +0.2 | −0.8 | +7.8 | 0.0 | +7.8 |
| M | SORT | Locked, x | +1.0 | +1.0 | +0.8 | −0.2 | +8.6 | +1.2 | +8.4 |
| M | SORT | Locked, x and y | +0.4 | +0.2 | +0.4 | −0.4 | +4.8 | 0.0 | +7.8 |
| M | ByteTrack | Independent | +7.4 | +3.2 | +3.4 | +1.0 | +8.4 | 0.0 | +5.6 |
| M | ByteTrack | Locked, x | +1.8 | +0.4 | +1.8 | +1.8 | +19.4 | −0.6 | +11.4 |
| M | ByteTrack | Locked, x and y | +1.4 | −1.0 | +4.6 | +1.0 | +12.0 | +0.6 | +7.4 |

**Table A6. ID switches per video, single pass → average of 8.** Both at threshold 0.6.

| Detector | Tracker | 02 | 04 | 05 | 09 | 10 | 11 | 13 | All |
|---|---|---|---|---|---|---|---|---|---|
| S | SORT | 45 → 39 | 98 → 69 | 84 → 65 | 34 → 37 | 122 → 104 | 32 → 25 | 77 → 42 | 492 → 381 |
| S | ByteTrack | 55 → 35 | 59 → 53 | 86 → 78 | 39 → 31 | 111 → 85 | 29 → 20 | 45 → 31 | 424 → 333 |
| M | SORT | 55 → 44 | 71 → 59 | 81 → 80 | 37 → 34 | 130 → 126 | 25 → 24 | 78 → 65 | 477 → 432 |
| M | ByteTrack | 50 → 37 | 57 → 37 | 78 → 89 | 36 → 30 | 124 → 107 | 16 → 19 | 42 → 49 | 403 → 368 |

**Table A7. Detection quality of each version.** Frame-to-frame jitter in % of height, average precision in %.

| Detector | Version | Centre jitter | Size jitter | AP50 | AP75 |
|---|---|---|---|---|---|
| S | Random shift | 1.53 | 2.77 | 78.59 | 46.49 |
| S | Single | 1.32 | 2.30 | 78.91 | 46.49 |
| S | Box only | 1.14 | 1.85 | 79.21 | 47.64 |
| S | Score only | 1.28 | 2.24 | 78.98 | 46.55 |
| S | Average of 2 | 1.19 | 2.00 | 79.18 | 47.22 |
| S | Average of 4 | 1.12 | 1.83 | 79.26 | 47.53 |
| S | Average of 8 | 1.09 | 1.76 | 79.26 | 47.79 |
| M | Random shift | 1.37 | 2.35 | 79.21 | 46.86 |
| M | Single | 1.26 | 2.08 | 79.31 | 46.88 |
| M | Box only | 1.13 | 1.76 | 79.53 | 47.63 |
| M | Score only | 1.23 | 2.04 | 79.30 | 46.88 |
| M | Average of 2 | 1.16 | 1.86 | 79.38 | 47.48 |
| M | Average of 4 | 1.12 | 1.75 | 79.49 | 47.70 |
| M | Average of 8 | 1.10 | 1.71 | 79.49 | 47.70 |

**Table A8. Tracking results of each version at threshold 0.6.** Random shift is the mean of three runs.

| Pair | Version | ID switches | Change, % (95% interval) | Videos down | p | IDF1 | HOTA | Recall |
|---|---|---|---|---|---|---|---|---|
| S, SORT | Random shift | 487.7 | −0.9 (−4.6 to +4.2) | 3/7 | 0.781 | 52.2 | 41.6 | 48.8 |
| S, SORT | Single | 492 | – | – | – | 52.4 | 41.9 | 49.8 |
| S, SORT | Box only | 481 | −2.2 (−6.5 to +1.9) | 5/7 | 0.391 | 52.0 | 41.9 | 49.7 |
| S, SORT | Score only | 402 | −18.3 (−27.3 to −8.9) | 6/7 | 0.031 | 52.4 | 41.6 | 48.5 |
| S, SORT | Average of 2 | 452 | −8.1 (−10.2 to −5.0) | 6/7 | 0.031 | 51.3 | 41.5 | 49.2 |
| S, SORT | Average of 4 | 409 | −16.9 (−23.6 to −9.1) | 6/7 | 0.047 | 52.9 | 42.0 | 48.8 |
| S, SORT | Average of 8 | 381 | −22.6 (−32.7 to −12.7) | 6/7 | 0.031 | 52.3 | 41.7 | 48.5 |
| S, ByteTrack | Random shift | 400.7 | −5.5 (−12.2 to −0.1) | 5/7 | 0.109 | 55.6 | 44.0 | 55.9 |
| S, ByteTrack | Single | 424 | – | – | – | 53.6 | 43.4 | 55.8 |
| S, ByteTrack | Box only | 409 | −3.5 (−7.0 to −0.9) | 5/7 | 0.062 | 54.0 | 43.5 | 55.9 |
| S, ByteTrack | Score only | 340 | −19.8 (−26.7 to −15.6) | 7/7 | 0.016 | 55.8 | 44.2 | 54.5 |
| S, ByteTrack | Average of 2 | 355 | −16.3 (−27.6 to −7.5) | 6/7 | 0.031 | 56.6 | 44.7 | 55.6 |
| S, ByteTrack | Average of 4 | 347 | −18.2 (−30.5 to −7.7) | 6/7 | 0.031 | 55.6 | 44.0 | 55.2 |
| S, ByteTrack | Average of 8 | 333 | −21.5 (−29.3 to −14.5) | 7/7 | 0.016 | 55.9 | 44.2 | 54.9 |
| M, SORT | Random shift | 450.3 | −5.6 (−11.9 to −0.4) | 6/7 | 0.109 | 53.4 | 43.2 | 49.3 |
| M, SORT | Single | 477 | – | – | – | 53.4 | 43.5 | 50.0 |
| M, SORT | Box only | 469 | −1.7 (−4.7 to +1.8) | 4/7 | 0.469 | 53.8 | 43.7 | 50.0 |
| M, SORT | Score only | 433 | −9.2 (−16.0 to −3.2) | 5/7 | 0.062 | 54.2 | 43.8 | 49.4 |
| M, SORT | Average of 2 | 447 | −6.3 (−9.6 to −3.2) | 6/7 | 0.031 | 53.9 | 43.8 | 49.6 |
| M, SORT | Average of 4 | 440 | −7.8 (−13.5 to −2.8) | 6/7 | 0.031 | 54.3 | 43.6 | 49.5 |
| M, SORT | Average of 8 | 432 | −9.4 (−16.0 to −4.3) | 7/7 | 0.016 | 54.3 | 43.9 | 49.4 |
| M, ByteTrack | Random shift | 416.7 | +3.4 (−5.3 to +14.0) | 3/7 | 0.641 | 56.4 | 45.0 | 56.8 |
| M, ByteTrack | Single | 403 | – | – | – | 55.5 | 45.0 | 56.7 |
| M, ByteTrack | Box only | 393 | −2.5 (−11.5 to +9.0) | 4/7 | 0.781 | 57.0 | 45.6 | 57.1 |
| M, ByteTrack | Score only | 377 | −6.5 (−16.3 to +7.4) | 4/7 | 0.438 | 56.3 | 44.9 | 55.9 |
| M, ByteTrack | Average of 2 | 378 | −6.2 (−18.6 to +6.7) | 4/7 | 0.438 | 57.5 | 45.6 | 55.9 |
| M, ByteTrack | Average of 4 | 384 | −4.7 (−21.5 to +12.3) | 4/7 | 0.625 | 57.6 | 45.4 | 56.3 |
| M, ByteTrack | Average of 8 | 368 | −8.7 (−22.1 to +6.9) | 4/7 | 0.328 | 57.0 | 45.5 | 55.9 |

**Table A9. All versions against the single pass, mean of the four pairs.** Random shift is the mean of two runs.

| Comparison | Version | Change, % (95% interval) | Videos down | p |
|---|---|---|---|---|
| Same threshold | Average of 8 | −15.5 (−22.1 to −9.5) | 7/7 | 0.016 |
| Same threshold | Score only | −13.4 (−19.9 to −7.0) | 7/7 | 0.016 |
| Same threshold | Box only | −2.5 (−5.7 to +1.1) | 4/7 | 0.250 |
| Same threshold | Random shift | −1.3 (−5.0 to +2.1) | 5/7 | 0.547 |
| Equal recall, single raised | Average of 8 | −10.4 (−15.2 to −5.7) | 7/7 | 0.016 |
| Equal recall, single raised | Score only | −6.9 (−11.8 to −2.7) | 7/7 | 0.016 |
| Equal recall, single raised | Box only | −3.5 (−6.7 to +0.1) | 4/7 | 0.125 |
| Equal recall, single raised | Random shift | +0.5 (−3.2 to +4.6) | 5/7 | 0.859 |
| Equal recall, version lowered | Average of 8 | −8.9 (−13.6 to −4.4) | 7/7 | 0.016 |
| Equal recall, version lowered | Score only | −8.0 (−12.6 to −3.4) | 7/7 | 0.016 |
| Equal recall, version lowered | Box only | −3.1 (−6.4 to +0.4) | 4/7 | 0.156 |
| Equal recall, version lowered | Random shift | +1.7 (−2.6 to +6.0) | 2/7 | 0.391 |

**Table A10. Each pair at equal recall, with the single-pass threshold raised.** Random shift is the mean of two runs.

| Pair | Version | Threshold, single | Recall, % | ID switches | Change, % | Videos down | p | IDF1 change |
|---|---|---|---|---|---|---|---|---|
| S, SORT | Average of 8 | 0.625 | 48.5 | 454 → 381 | −16.1 | 6/7 | 0.047 | 0.37 |
| S, ByteTrack | Average of 8 | 0.618 | 54.9 | 384 → 333 | −13.4 | 7/7 | 0.016 | 1.72 |
| M, SORT | Average of 8 | 0.612 | 49.4 | 468 → 432 | −7.7 | 7/7 | 0.016 | 1.08 |
| M, ByteTrack | Average of 8 | 0.614 | 55.9 | 385 → 368 | −4.4 | 4/7 | 0.547 | 1.44 |
| S, SORT | Score only | 0.626 | 48.5 | 452 → 402 | −11.0 | 6/7 | 0.047 | 0.48 |
| S, ByteTrack | Score only | 0.625 | 54.5 | 367 → 340 | −7.3 | 6/7 | 0.031 | 1.26 |
| M, SORT | Score only | 0.613 | 49.4 | 467 → 433 | −7.4 | 6/7 | 0.031 | 0.94 |
| M, ByteTrack | Score only | 0.615 | 55.9 | 385 → 377 | −2.1 | 4/7 | 0.719 | 0.70 |
| S, SORT | Box only | 0.600 | 49.7 | 492 → 481 | −2.2 | 5/7 | 0.391 | −0.40 |
| S, ByteTrack | Box only | 0.599 | 55.9 | 426 → 409 | −4.0 | 5/7 | 0.062 | 0.36 |
| M, SORT | Box only | 0.599 | 50.0 | 479 → 469 | −2.1 | 5/7 | 0.281 | 0.36 |
| M, ByteTrack | Box only | 0.590 | 57.1 | 417 → 393 | −5.8 | 5/7 | 0.359 | 1.27 |
| S, SORT | Random shift | 0.620 | 48.7 | 461 → 488.5 | +6.0 | 0/7 | 0.016 | −0.13 |
| S, ByteTrack | Random shift | 0.600 | 55.9 | 425 → 406.5 | −4.3 | 6/7 | 0.156 | 2.04 |
| M, SORT | Random shift | 0.613 | 49.3 | 467 → 455 | −2.6 | 5/7 | 0.422 | −0.26 |
| M, ByteTrack | Random shift | 0.596 | 56.9 | 409 → 420 | +2.8 | 3/7 | 0.625 | 0.74 |

**Table A11. Controls for each pair, at equal recall.** ID switches: second version → first version. The threshold of the second version is adjusted.

| Comparison | Pair | Threshold, second | Recall, % | ID switches | Change, % | Videos down | p |
|---|---|---|---|---|---|---|---|
| Shifts vs light | S, SORT | 0.597 | 48.5 | 412 → 381 | −7.6 | 6/7 | 0.062 |
| Shifts vs light | S, ByteTrack | 0.598 | 54.9 | 362 → 333 | −8.1 | 5/7 | 0.328 |
| Shifts vs light | M, SORT | 0.600 | 49.4 | 441 → 432 | −2.2 | 5/7 | 0.594 |
| Shifts vs light | M, ByteTrack | 0.607 | 55.9 | 363 → 368 | +1.3 | 5/7 | 0.875 |
| Shifts vs noise | S, SORT | 0.554 | 48.5 | 499 → 381 | −23.7 | 6/7 | 0.031 |
| Shifts vs noise | S, ByteTrack | 0.568 | 54.9 | 404 → 333 | −17.6 | 7/7 | 0.016 |
| Shifts vs noise | M, SORT | 0.592 | 49.4 | 473 → 432 | −8.7 | 6/7 | 0.047 |
| Shifts vs noise | M, ByteTrack | 0.605 | 55.9 | 369 → 368 | −0.4 | 4/7 | 0.984 |
| Shifts vs single | S, SORT | 0.625 | 48.5 | 454 → 381 | −16.1 | 6/7 | 0.047 |
| Shifts vs single | S, ByteTrack | 0.618 | 54.9 | 384 → 333 | −13.4 | 7/7 | 0.016 |
| Shifts vs single | M, SORT | 0.612 | 49.4 | 468 → 432 | −7.7 | 7/7 | 0.016 |
| Shifts vs single | M, ByteTrack | 0.614 | 55.9 | 385 → 368 | −4.4 | 4/7 | 0.547 |
| Light vs single | S, SORT | 0.627 | 48.4 | 449 → 408 | −9.2 | 7/7 | 0.016 |
| Light vs single | S, ByteTrack | 0.619 | 54.8 | 381 → 359 | −5.7 | 6/7 | 0.297 |
| Light vs single | M, SORT | 0.612 | 49.4 | 468 → 441 | −5.7 | 5/7 | 0.297 |
| Light vs single | M, ByteTrack | 0.607 | 56.3 | 394 → 369 | −6.4 | 5/7 | 0.297 |
| Noise vs single | S, SORT | 0.659 | 46.6 | 411 → 408 | −0.7 | 5/7 | 0.844 |
| Noise vs single | S, ByteTrack | 0.640 | 53.8 | 334 → 356 | +6.7 | 2/7 | 0.266 |
| Noise vs single | M, SORT | 0.619 | 49.1 | 463 → 470 | +1.6 | 3/7 | 0.438 |
| Noise vs single | M, ByteTrack | 0.610 | 56.1 | 390 → 374 | −4.2 | 5/7 | 0.469 |

**Table A12. All secondary regressions.** Odds ratio per standard deviation. p-values are uncorrected.

| Model | Predictor | Odds ratio (95% interval) | Videos above 1 | p |
|---|---|---|---|---|
| No controls | Score sensitivity | 1.34 (1.15 to 1.53) | 6/7 | 0.031 |
| No controls | Box sensitivity | 1.67 (1.40 to 2.05) | 7/7 | 0.016 |
| Scene controls only | Score sensitivity | 1.17 (1.00 to 1.35) | 5/7 | 0.125 |
| Scene controls only | Box sensitivity | 1.40 (1.28 to 1.54) | 7/7 | 0.016 |
| All controls, 5 frames | Score sensitivity | 0.82 (0.76 to 0.89) | 0/7 | 0.016 |
| All controls, 5 frames | Box sensitivity | 1.11 (1.07 to 1.16) | 7/7 | 0.016 |
| All controls, 20 frames | Score sensitivity | 1.01 (0.84 to 1.19) | 5/7 | 0.922 |
| All controls, 20 frames | Box sensitivity | 1.16 (1.10 to 1.23) | 7/7 | 0.016 |
| Ordinary flicker and jitter | Score flicker | 0.94 (0.85 to 1.05) | 2/7 | 0.359 |
| Ordinary flicker and jitter | Box jitter | 1.15 (1.11 to 1.19) | 7/7 | 0.016 |
| All four together | Score sensitivity | 0.91 (0.78 to 1.08) | 2/7 | 0.344 |
| All four together | Box sensitivity | 1.02 (0.90 to 1.14) | 3/7 | 0.688 |
| All four together | Score flicker | 0.98 (0.87 to 1.09) | 3/7 | 0.781 |
| All four together | Box jitter | 1.15 (1.07 to 1.27) | 7/7 | 0.016 |
| YOLOX-S, SORT only | Score sensitivity | 0.84 (0.75 to 0.96) | 2/7 | 0.062 |
| YOLOX-S, SORT only | Box sensitivity | 1.24 (1.12 to 1.41) | 7/7 | 0.016 |
| YOLOX-S, ByteTrack only | Score sensitivity | 0.96 (0.77 to 1.18) | 3/7 | 0.766 |
| YOLOX-S, ByteTrack only | Box sensitivity | 1.06 (0.95 to 1.19) | 5/7 | 0.453 |
| YOLOX-M, SORT only | Score sensitivity | 0.94 (0.79 to 1.10) | 3/7 | 0.531 |
| YOLOX-M, SORT only | Box sensitivity | 1.22 (1.03 to 1.41) | 5/7 | 0.078 |
| YOLOX-M, ByteTrack only | Score sensitivity | 0.91 (0.77 to 1.07) | 3/7 | 0.312 |
| YOLOX-M, ByteTrack only | Box sensitivity | 1.13 (1.01 to 1.26) | 5/7 | 0.094 |
| Check A | Score sensitivity | 0.92 (0.80 to 1.06) | 3/7 | 0.344 |
| Check A | Box sensitivity | 1.04 (0.96 to 1.13) | 4/7 | 0.375 |
| Check A | Score while seen | 0.21 (0.12 to 0.34) | 0/7 | 0.016 |
| Check B | Score sensitivity | 0.92 (0.84 to 1.02) | 2/7 | 0.188 |
| Check B | Box sensitivity | 1.05 (1.00 to 1.11) | 5/7 | 0.141 |
| Check B | Score while seen | 0.19 (0.11 to 0.32) | 0/7 | 0.016 |
| Check B | Missed frames | 1.60 (1.44 to 1.74) | 7/7 | 0.016 |
| Check C | Score sensitivity | 1.21 (1.00 to 1.43) | 5/7 | 0.125 |
| Check C | Box sensitivity | 1.04 (0.98 to 1.13) | 4/7 | 0.359 |
| Check C | Score while seen | 0.43 (0.29 to 0.63) | 0/7 | 0.016 |
| Check C | Missed frames | 0.93 (0.87 to 1.00) | 2/7 | 0.125 |
| Main, no rows dropped | Score sensitivity | 0.88 (0.76 to 1.00) | 3/7 | 0.156 |
| Main, no rows dropped | Box sensitivity | 1.13 (1.07 to 1.19) | 6/7 | 0.031 |
| Main, no rows dropped | Average score | 0.18 (0.11 to 0.28) | 0/7 | 0.016 |
| Check C, YOLOX-S, SORT only | Score sensitivity | 1.25 (1.07 to 1.40) | 6/7 | 0.047 |
| Check C, YOLOX-S, SORT only | Box sensitivity | 1.03 (0.96 to 1.12) | 3/7 | 0.547 |
| Check C, YOLOX-S, ByteTrack only | Score sensitivity | 1.27 (0.99 to 1.57) | 5/7 | 0.125 |
| Check C, YOLOX-S, ByteTrack only | Box sensitivity | 1.02 (0.94 to 1.11) | 4/7 | 0.766 |
| Check C, YOLOX-M, SORT only | Score sensitivity | 1.24 (1.03 to 1.46) | 5/7 | 0.078 |
| Check C, YOLOX-M, SORT only | Box sensitivity | 1.06 (0.95 to 1.20) | 4/7 | 0.422 |
| Check C, YOLOX-M, ByteTrack only | Score sensitivity | 1.15 (0.91 to 1.49) | 4/7 | 0.391 |
| Check C, YOLOX-M, ByteTrack only | Box sensitivity | 1.14 (1.01 to 1.27) | 6/7 | 0.078 |

**Table A13. Prediction on the video left out of training.** Area under the curve.

| Predictors | 02 | 04 | 05 | 09 | 10 | 11 | 13 | Mean |
|---|---|---|---|---|---|---|---|---|
| Controls only | 0.899 | 0.930 | 0.875 | 0.916 | 0.914 | 0.949 | 0.871 | 0.908 |
| Controls + score sensitivity | 0.900 | 0.931 | 0.875 | 0.917 | 0.913 | 0.949 | 0.868 | 0.908 |
| Controls + box sensitivity | 0.899 | 0.933 | 0.876 | 0.917 | 0.915 | 0.949 | 0.872 | 0.909 |
| Controls + both | 0.901 | 0.936 | 0.876 | 0.917 | 0.915 | 0.948 | 0.869 | 0.909 |
| Controls + ordinary flicker and jitter | 0.901 | 0.933 | 0.879 | 0.917 | 0.913 | 0.950 | 0.874 | 0.910 |