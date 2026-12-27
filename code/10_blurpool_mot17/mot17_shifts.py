"""Eight shifted passes on every MOT17 frame for one trained detector. Usage: python mot17_shifts.py <plain|blur> <settings.json>"""
import os, sys, json, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, torch


def main(kind, c):
    sys.path.insert(0, c['yolox'])
    from data_lib import canvas, detect, to_image, load_seq
    from blur_lib import build
    d = torch.load(f"{c['models']}/{kind}.pth", map_location='cpu', weights_only=False); assert d['step'] == 16752, 'not the final model of step 9'
    net = build(kind, 3); net.load_state_dict(d['model']); net = net.eval().cuda().half(); net.head.decode_in_inference = False
    SH = [(5 * i % 32, 11 * i % 32) for i in range(8)]; t0 = time.time()
    with ThreadPoolExecutor(2) as ex:
        for s in c['videos']:
            f = f"{c['out']}/dets_{kind}_{s}.npz"
            if os.path.exists(f): continue
            q = load_seq(s); n = min(q['n'], c['frames']); rows = []
            for a in range(0, n, 32):
                for t, x in zip(range(a, n), ex.map(lambda t: canvas(f"{q['dir']}/img1/{t + 1:06d}.jpg", q['r']), range(a, min(a + 32, n)))):
                    x = x.cuda().float()
                    for k, b in enumerate(detect(net, torch.stack([torch.roll(x, (dy, dx), (-2, -1)) for dx, dy in SH]))):
                        b = to_image(b, q['r'], *SH[k]); rows.append(np.c_[np.full(len(b), t), np.full(len(b), k), b])
            np.savez_compressed(f + '.part.npz', d=np.concatenate(rows).astype(np.float32)); os.replace(f + '.part.npz', f)
            print(f'{kind} {s}: {n} frames, {time.time() - t0:.0f}s', flush=True)
    print(kind, 'finished', flush=True)


if __name__ == '__main__': main(sys.argv[1], json.load(open(sys.argv[2])))
