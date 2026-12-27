**Table A14. DanceTrack: all comparisons at equal recall.** Means over both detectors. The third column says which version’s threshold is adjusted. The first row is the main test.

| Comparison | Trackers | Adjusted | Change, % (95% interval) | Videos down | p |
|---|---|---|---|---|---|
| Shifts vs light | SORT, ByteTrack | Second | −8.0 (−12.9 to −3.6) | 19/25 | 0.001 |
| Shifts vs light | OC-SORT, BoT-SORT | Second | −9.6 (−15.1 to −4.4) | 20/25 | 0.002 |
| Shifts vs light | All four | Second | −8.8 (−13.8 to −4.4) | 19/25 | <0.001 |
| Shifts vs light | SORT, ByteTrack | First | −7.8 (−12.8 to −3.3) | 18/25 | 0.002 |
| Shifts vs light | OC-SORT, BoT-SORT | First | −8.9 (−14.5 to −3.9) | 19/25 | 0.002 |
| Shifts vs light | All four | First | −8.3 (−13.3 to −3.9) | 19/25 | <0.001 |
| Shifts vs single | SORT, ByteTrack | Second | −13.0 (−18.7 to −7.9) | 22/25 | <0.001 |
| Shifts vs single | OC-SORT, BoT-SORT | Second | −15.1 (−20.0 to −10.6) | 24/25 | <0.001 |
| Shifts vs single | All four | Second | −14.0 (−19.2 to −9.5) | 24/25 | <0.001 |
| Shifts vs single | SORT, ByteTrack | First | −13.4 (−18.4 to −9.0) | 25/25 | <0.001 |
| Shifts vs single | OC-SORT, BoT-SORT | First | −15.5 (−20.7 to −10.8) | 25/25 | <0.001 |
| Shifts vs single | All four | First | −14.4 (−19.4 to −10.1) | 25/25 | <0.001 |
| Light vs single | SORT, ByteTrack | Second | −5.4 (−8.7 to −2.5) | 19/25 | <0.001 |
| Light vs single | OC-SORT, BoT-SORT | Second | −6.5 (−10.0 to −3.2) | 21/25 | <0.001 |
| Light vs single | All four | Second | −5.9 (−8.7 to −3.4) | 23/25 | <0.001 |
| Light vs single | SORT, ByteTrack | First | −5.2 (−8.9 to −1.5) | 20/25 | 0.013 |
| Light vs single | OC-SORT, BoT-SORT | First | −6.1 (−9.4 to −2.8) | 21/25 | 0.001 |
| Light vs single | All four | First | −5.6 (−8.9 to −2.3) | 21/25 | 0.003 |

**Table A15. DanceTrack: each pair at equal recall.** ID switches: second version → first version. The threshold of the second version is adjusted.

| Comparison | Pair | Threshold, second | Recall, % | ID switches | Change, % | Videos down | p | IDF1 change |
|---|---|---|---|---|---|---|---|---|
| Shifts vs light | S, SORT | 0.597 | 65.1 | 1014 → 931 | −8.2 | 16/25 | 0.031 | 1.54 |
| Shifts vs light | S, ByteTrack | 0.580 | 75.5 | 1047 → 900 | −14.0 | 19/25 | 0.002 | 1.62 |
| Shifts vs light | S, OC-SORT | 0.597 | 65.2 | 979 → 866 | −11.6 | 17/25 | 0.006 | 2.58 |
| Shifts vs light | S, BoT-SORT | 0.577 | 76.9 | 1056 → 945 | −10.5 | 16/25 | 0.027 | 2.20 |
| Shifts vs light | M, SORT | 0.600 | 69.5 | 963 → 892 | −7.4 | 16/25 | 0.015 | 0.95 |
| Shifts vs light | M, ByteTrack | 0.589 | 78.3 | 968 → 945 | −2.4 | 15/25 | 0.403 | 1.22 |
| Shifts vs light | M, OC-SORT | 0.600 | 69.6 | 922 → 873 | −5.3 | 14/25 | 0.074 | 0.84 |
| Shifts vs light | M, BoT-SORT | 0.575 | 79.7 | 1136 → 1014 | −10.7 | 17/25 | 0.002 | 1.90 |
| Shifts vs single | S, SORT | 0.641 | 65.1 | 1090 → 931 | −14.6 | 17/25 | 0.001 | 2.64 |
| Shifts vs single | S, ByteTrack | 0.619 | 75.5 | 1070 → 900 | −15.9 | 20/25 | <0.001 | 0.20 |
| Shifts vs single | S, OC-SORT | 0.641 | 65.2 | 1082 → 866 | −20.0 | 23/25 | <0.001 | 4.82 |
| Shifts vs single | S, BoT-SORT | 0.613 | 76.9 | 1121 → 945 | −15.7 | 19/25 | <0.001 | 0.71 |
| Shifts vs single | M, SORT | 0.636 | 69.5 | 1028 → 892 | −13.3 | 18/25 | <0.001 | 2.78 |
| Shifts vs single | M, ByteTrack | 0.614 | 78.3 | 1028 → 945 | −8.1 | 20/25 | <0.001 | 1.00 |
| Shifts vs single | M, OC-SORT | 0.635 | 69.6 | 992 → 873 | −12.0 | 21/25 | <0.001 | 2.88 |
| Shifts vs single | M, BoT-SORT | 0.600 | 79.7 | 1162 → 1014 | −12.7 | 15/25 | 0.003 | 2.10 |
| Light vs single | S, SORT | 0.644 | 64.9 | 1081 → 1006 | −7.0 | 17/25 | 0.046 | 1.01 |
| Light vs single | S, ByteTrack | 0.638 | 75.0 | 1037 → 1019 | −1.7 | 14/25 | 0.628 | −1.06 |
| Light vs single | S, OC-SORT | 0.644 | 65.0 | 1074 → 972 | −9.5 | 18/25 | 0.010 | 2.13 |
| Light vs single | S, BoT-SORT | 0.629 | 76.4 | 1058 → 1010 | −4.5 | 15/25 | 0.121 | −1.16 |
| Light vs single | M, SORT | 0.636 | 69.5 | 1028 → 963 | −6.3 | 18/25 | 0.012 | 1.84 |
| Light vs single | M, ByteTrack | 0.620 | 78.2 | 1017 → 950 | −6.6 | 17/25 | 0.074 | −0.03 |
| Light vs single | M, OC-SORT | 0.635 | 69.6 | 992 → 922 | −7.1 | 21/25 | 0.001 | 2.04 |
| Light vs single | M, BoT-SORT | 0.618 | 79.4 | 1124 → 1069 | −4.9 | 14/25 | 0.068 | 0.87 |

**Table A16. DanceTrack: tracking results at threshold 0.6.** ID switches, recall and IDF1 over all videos together; HOTA and AssA are means over videos, in %.

| Pair | Version | ID switches | Recall | IDF1 | HOTA | AssA |
|---|---|---|---|---|---|---|
| S, SORT | Single | 1216 | 67.1 | 47.3 | 39.8 | 29.9 |
| S, SORT | Light | 1006 | 64.9 | 49.3 | 40.4 | 31.8 |
| S, SORT | Shifts | 931 | 65.1 | 50.9 | 41.9 | 33.9 |
| S, ByteTrack | Single | 1102 | 76.0 | 54.8 | 44.4 | 34.8 |
| S, ByteTrack | Light | 1019 | 75.0 | 53.5 | 43.7 | 33.8 |
| S, ByteTrack | Shifts | 900 | 75.5 | 54.9 | 44.3 | 34.6 |
| S, OC-SORT | Single | 1205 | 67.1 | 47.1 | 41.2 | 31.0 |
| S, OC-SORT | Light | 972 | 65.0 | 49.5 | 41.8 | 32.9 |
| S, OC-SORT | Shifts | 866 | 65.2 | 52.2 | 44.0 | 35.7 |
| S, BoT-SORT | Single | 1171 | 77.3 | 55.6 | 48.6 | 38.9 |
| S, BoT-SORT | Light | 1010 | 76.4 | 54.9 | 48.0 | 38.4 |
| S, BoT-SORT | Shifts | 945 | 76.9 | 56.5 | 49.3 | 39.7 |
| M, SORT | Single | 1085 | 70.9 | 51.3 | 44.3 | 34.8 |
| M, SORT | Light | 963 | 69.5 | 52.7 | 44.4 | 35.5 |
| M, SORT | Shifts | 892 | 69.5 | 53.6 | 45.1 | 36.3 |
| M, ByteTrack | Single | 1051 | 78.6 | 55.1 | 45.6 | 35.4 |
| M, ByteTrack | Light | 950 | 78.2 | 55.2 | 45.7 | 35.7 |
| M, ByteTrack | Shifts | 945 | 78.3 | 56.2 | 46.2 | 36.1 |
| M, OC-SORT | Single | 1070 | 70.9 | 52.1 | 46.4 | 36.4 |
| M, OC-SORT | Light | 922 | 69.6 | 53.7 | 47.0 | 37.8 |
| M, OC-SORT | Shifts | 873 | 69.6 | 54.5 | 47.9 | 38.9 |
| M, BoT-SORT | Single | 1163 | 79.7 | 56.3 | 51.3 | 41.1 |
| M, BoT-SORT | Light | 1069 | 79.4 | 57.2 | 51.3 | 41.1 |
| M, BoT-SORT | Shifts | 1014 | 79.7 | 58.4 | 52.6 | 42.9 |