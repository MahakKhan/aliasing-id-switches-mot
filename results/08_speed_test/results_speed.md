# Speed test: 1 vs 8 passes (Colab, Tesla T4, 2 CPU cores, torch 2.14.1+cu130, 26 Dec 2026)
210 MOT17 frames (30 per video), 864x1472, half precision, 8 shifts in one batch, 3 repeats. ms per frame: mean (min-max).

| model | passes | detector only | with image loading | fusion (extra) |
|---|---|---|---|---|
| yolox-s | 1 | 16.9 (15.7-17.6) | 27.9 (25.5-29.9) | - |
| yolox-s | 8 | 150.6 (141.6-158.1) | 158.7 (148.3-164.9) | 3.2 (2.5-3.6) |
| yolox-m | 1 | 36.0 (36.0-36.0) | 42.2 (40.3-43.7) | - |
| yolox-m | 8 | 354.9 (354.0-355.7) | 356.4 (355.2-358.3) | 2.0 (2.0-2.1) |

yolox-s: detector 59.2 vs 6.6 fps (8.9x) | with loading 35.8 vs 6.3 fps (5.7x)
yolox-m: detector 27.8 vs 2.8 fps (9.9x) | with loading 23.7 vs 2.8 fps (8.4x)
Notebook: 08_speed.ipynb, https://colab.research.google.com/drive/1IBkmfnOue2Sh4Z_gXAz6qxuQkL_-bvll
