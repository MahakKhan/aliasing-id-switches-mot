# DanceTrack full run, Kaggle version 2, finished 2026-12-26 (read off the notebook page)
25 videos, 11,985 frames. Change in ID switches at equal recall ("reference matched"), mean over videos.

| comparison | trackers | change % | CI low | CI high | videos down | p |
|---|---|---|---|---|---|---|
| shift vs light | SORT+ByteTrack (MAIN) | -8.001 | -12.945 | -3.630 | 19/25 | 0.001 |
| shift vs light | OC-SORT+BoT-SORT | -9.551 | -15.148 | -4.403 | 20/25 | 0.002 |
| shift vs light | all four | -8.776 | -13.760 | -4.369 | 19/25 | 0.001 |
| shift vs single | SORT+ByteTrack | -12.953 | -18.663 | -7.926 | 22/25 | 0.000 |
| shift vs single | OC-SORT+BoT-SORT | -15.114 | -19.978 | -10.647 | 24/25 | 0.000 |
| shift vs single | all four | -14.034 | -19.181 | -9.490 | 24/25 | 0.000 |
| light vs single | SORT+ByteTrack | -5.397 | -8.749 | -2.500 | 19/25 | 0.001 |
| light vs single | OC-SORT+BoT-SORT | -6.498 | -9.975 | -3.167 | 21/25 | 0.001 |
| light vs single | all four | -5.947 | -8.706 | -3.419 | 23/25 | 0.000 |

Version matched, shift vs light: -7.777 (18/25, p .002), -8.897 (19/25, .002), -8.337 (19/25, .001).

Shift vs light per pair (total switches; change %, videos down, p, IDF1 change):
S SORT -8.18 16 .03 +1.54 | S ByteTrack -14.04 19 .00 +1.62 | S OC-SORT -11.58 17 .01 +2.58 | S BoT-SORT -10.55 16 .03 +2.20
M SORT -7.39 16 .02 +0.95 | M ByteTrack -2.39 15 .40 +1.22 | M OC-SORT -5.34 14 .07 +0.84 | M BoT-SORT -10.74 17 .00 +1.90

Score disagreement (light / shift): M .0313/.0341, S .0397/.0437 (shifts about 10% larger).
HOTA at 0.6 (light, shift, single): M BoT 51.3 52.6 51.3; Byte 45.7 46.2 45.6; OC 47.0 47.9 46.4; SORT 44.4 45.1 44.3
S BoT 48.0 49.3 48.6; Byte 43.7 44.3 44.4; OC 41.8 44.0 41.2; SORT 40.4 41.9 39.8
