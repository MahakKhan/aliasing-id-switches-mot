"""Figure 1 of the paper: a real ID switch (MOT17-04, person 75, YOLOX-S with SORT). Usage: fig_example.py <frames folder> <output>"""
import sys, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image
plt.rcParams.update({'font.family': 'Arial', 'font.size': 11})
A, B, G = '#2a78d6', '#d9541e', '#555555'
P = [(503, 'Frame 503: tracked as ID 27', (722.0, 90.0, 47.0, 158.0), A, '-', 'ID 27, score 0.73'),
     (511, 'Frame 511: score below threshold', (731.36, 94.17, 57.83, 158.05), 'white', '--', 'no ID, score 0.58'),
     (517, 'Frame 517: tracked as ID 109', (739.0, 94.0, 59.0, 162.0), B, '-', 'ID 109, score 0.76')]
S = [.73, .77, .75, .73, .65, .64, .57, .57, .59, .56, .53, .58, .57, .50, .54, .65, .69, .76, .76, .76, .70, .70, .67]   # best score, frames 500-522
F = list(range(500, 523)); X0, Y0, W, H = 640, 50, 240, 240
fig = plt.figure(figsize=(9, 5.9)); gs = fig.add_gridspec(2, 3, height_ratios=[2.9, 1.7], hspace=.24, wspace=.05, left=.07, right=.985, top=.94, bottom=.1)
for k, (f, title, b, c, ls, lab) in enumerate(P):
    a = fig.add_subplot(gs[0, k]); a.imshow(Image.open(f'{sys.argv[1]}/{f:06d}.jpg').crop((X0, Y0, X0 + W, Y0 + H)), extent=(X0, X0 + W, Y0 + H, Y0), interpolation='lanczos')
    a.add_patch(Rectangle(b[:2], b[2], b[3], fill=False, ec=c, lw=2.6, ls=ls)); a.set_title(title, fontsize=11, fontweight='bold'); a.set_xticks([]); a.set_yticks([])
    a.text(b[0] + b[2] / 2, b[1] - 6, lab, ha='center', va='bottom', fontsize=10, color='black' if c == 'white' else 'white', bbox=dict(fc=c, ec='none', pad=2.5))
a = fig.add_subplot(gs[1, :]); a.axhline(.6, c=G, lw=1.2, ls='--'); a.text(522.4, .607, 'tracker threshold 0.6', ha='right', va='bottom', color=G, fontsize=10)
a.plot(F, S, c='#aaaaaa', lw=1.3, zorder=1)
for f, s in zip(F, S): a.plot(f, s, 'o', ms=6.5, mfc=A if f <= 505 else B if f >= 517 else 'white', mec=A if f <= 505 else B if f >= 517 else G, zorder=2)
for f, *_ in P: a.axvline(f, c='#dddddd', lw=1, zorder=0)
a.text(502.5, .81, 'ID 27', color=A, ha='center', fontweight='bold'); a.text(511, .81, 'no track on this person', color=G, ha='center'); a.text(519.5, .81, 'ID 109', color=B, ha='center', fontweight='bold')
a.set(xlim=(499.3, 522.7), ylim=(.45, .87), xlabel='Frame', ylabel='Best detection score'); a.set_xticks(range(500, 523, 2)); [a.spines[s].set_visible(False) for s in ('top', 'right')]
fig.savefig(sys.argv[2], dpi=190)
