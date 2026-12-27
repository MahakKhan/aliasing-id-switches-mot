"""Figure 3 of the paper: the same frame under the two controls. Same code, seed and strengths as notebook 04 (YOLOX-S). Usage: fig_controls.py <MOT17-09 frame 101> <output>"""
import sys, numpy as np, torch, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, torch.nn.functional as F
from PIL import Image
plt.rcParams.update({'font.family': 'Arial', 'font.size': 11})
CH, CW, X0, Y0, ST = 864, 1472, 8, 16, {'light': .402, 'noise': .030}
g = torch.Generator().manual_seed(0); P = torch.randn(7, 6, generator=g)
FIELD = F.interpolate(torch.randn(7, 1, 3, 5, generator=g), size=(CH, CW), mode='bicubic', align_corners=True); NOISE = torch.randn(7, 3, CH, CW, generator=g)
im = Image.open(sys.argv[1]).convert('RGB'); r = min(800 / im.height, 1440 / im.width); im = im.resize((round(im.width * r), round(im.height * r)), Image.BILINEAR); a = np.array(im)[..., ::-1].copy()
c = np.full((CH, CW, 3), 114, np.uint8); c[Y0:Y0 + a.shape[0], X0:X0 + a.shape[1]] = a; x = torch.from_numpy(c).permute(2, 0, 1).float()
def change(kind, s):
    y = x[None].repeat(3, 1, 1, 1) / 255
    if kind == 'light':
        p = (s * P[:3])[:, :, None, None, None]; y = y.clamp(1e-4, 1) ** p[:, 0].exp(); y = (y - .5) * (.5 * p[:, 1]).exp() + .5 + .15 * p[:, 2]
        y = y * (.3 * s * P[:3, 3:][:, :, None, None]).exp() * (.5 * s * FIELD[:3]).exp()
    else: y = y + s * NOISE[:3]
    return y.clamp(0, 1) * 255
show = lambda t: t.flip(0).permute(1, 2, 0).numpy().astype(np.uint8)[Y0:Y0 + a.shape[0], X0:X0 + a.shape[1]]
fig, ax = plt.subplots(2, 4, figsize=(9, 2.95))
for row, kind in zip(ax, ST):
    for i, (b, t) in enumerate(zip(row, [x] + list(change(kind, ST[kind])))): b.imshow(show(t)); b.set_xticks([]); b.set_yticks([]); b.set_title('Original' if i == 0 else f'{kind.capitalize()}, copy {i}', fontsize=10.5, fontweight='bold' if i else 'normal')
fig.subplots_adjust(left=.005, right=.995, top=.92, bottom=.01, wspace=.03, hspace=.2); fig.savefig(sys.argv[2], dpi=190)
