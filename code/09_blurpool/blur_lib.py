"""BlurPool for YOLOX, and a small training loop. Usage: python blur_lib.py <plain|blur> <settings.json>"""
import os, sys, json, time, copy, math
import numpy as np, cv2, torch, torch.nn as nn, torch.nn.functional as F
from data_lib import CH, CW

FILTERS = {1: [1.], 3: [1., 2., 1.], 5: [1., 4., 6., 4., 1.]}


class BlurConv(nn.Module):
    """Replaces a stride-2 layer: the same convolution at stride 1, then blur, then every second pixel (Zhang 2019)."""

    def __init__(self, weight, bn, act, pad, size):
        super().__init__()
        self.conv = nn.Conv2d(weight.shape[1], weight.shape[0], weight.shape[2], bias=False); self.conv.weight.data = weight.clone()
        self.bn, self.act, self.pad, self.half = bn, act, pad, size // 2
        a = torch.tensor(FILTERS[size]); k = a[:, None] * a[None]
        full = (k / k.sum())[None, None].repeat(weight.shape[0], 1, 1, 1); none = torch.zeros_like(full); none[:, :, size // 2, size // 2] = 1
        for n, v in (('full', full), ('none', none), ('k', full.clone())): self.register_buffer(n, v, persistent=False)

    def strength(self, a):
        """0 = no blur (the original layer), 1 = full blur."""
        self.k = (1 - a) * self.none + a * self.full

    def forward(self, x):
        x = self.act(self.bn(self.conv(F.pad(x, self.pad)))); h = self.half
        return F.conv2d(F.pad(x, (h,) * 4, mode='reflect') if h else x, self.k.to(x.dtype), stride=2, groups=x.shape[1])


def focus_weight(w):
    """The input layer cuts the image into 2x2 blocks and applies a 3x3 convolution. The same thing as one 6x6 convolution."""
    v = w.new_zeros(w.shape[0], 3, 6, 6)
    for b, (dy, dx) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]): v[:, :, dy::2, dx::2] = w[:, 3 * b:3 * b + 3]
    return v


def add_blurpool(net, size):
    """Changes all seven resolution-halving layers of a YOLOX model in place, keeping their trained weights."""
    b = net.backbone.backbone; n = 0; f = b.stem.conv
    b.stem = BlurConv(focus_weight(f.conv.weight.data), f.bn, f.act, (2, 3, 2, 3), size)
    for parent, key in [(b.dark2, 0), (b.dark3, 0), (b.dark4, 0), (b.dark5, 0), (net.backbone, 'bu_conv2'), (net.backbone, 'bu_conv1')]:
        m = parent[key] if isinstance(key, int) else getattr(parent, key); assert m.conv.stride == (2, 2) and m.conv.kernel_size == (3, 3)
        new = BlurConv(m.conv.weight.data, m.bn, m.act, (1, 1, 1, 1), size)
        if isinstance(key, int): parent[key] = new
        else: setattr(parent, key, new)
    assert not [m for m in net.modules() if isinstance(m, nn.Conv2d) and m.stride != (1, 1)]
    return net


def build(kind, size, weights=None, name='yolox-s'):
    from yolox.exp import get_exp
    net = get_exp(None, name).get_model()
    if weights: net.load_state_dict(torch.load(weights, map_location='cpu', weights_only=False)['model'])
    if kind == 'blur': add_blurpool(net, size)
    return net


class Frames(torch.utils.data.Dataset):
    """Training images with random flip, size, position and colour. The changes depend only on (seed, epoch, image), so both models see the same ones."""

    def __init__(self, items, order, seed, hw=(CH, CW)): self.items, self.order, self.seed, self.hw = items, order, seed, hw
    def __len__(self): return len(self.order)

    def __getitem__(self, i):
        cv2.setNumThreads(0); e, j = self.order[i]; path, boxes = self.items[j]; g = np.random.default_rng((self.seed, int(e), int(j))); H, W = self.hw
        im = cv2.imread(path); h, w = im.shape[:2]; b = np.array(boxes, float).reshape(-1, 4)
        s = min(W / 1472 * 1440 / w, H / 864 * 800 / h) * g.uniform(.6, 1.1); a, c = W - w * s, H - h * s
        ox, oy = g.uniform(min(a, 0), max(a, 0)), g.uniform(min(c, 0), max(c, 0)); x0, x1 = b[:, 0], b[:, 0] + b[:, 2]
        M = np.array([[s, 0, ox], [0, s, oy]])
        if g.random() < .5: M[0] = [-s, 0, ox + s * w]; x0, x1 = w - x1, w - x0
        im = cv2.warpAffine(im, M + np.array([[0, 0, (s - 1) / 2 if M[0, 0] > 0 else -(s + 1) / 2], [0, 0, (s - 1) / 2]]), (W, H), flags=cv2.INTER_LINEAR, borderValue=(114,) * 3)
        d = (g.uniform(-1, 1, 3) * [5, 30, 30] * g.integers(0, 2, 3)).astype(np.int16); v = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.int16)
        v[..., 0] = (v[..., 0] + d[0]) % 180; v[..., 1:] = np.clip(v[..., 1:] + d[1:], 0, 255); im = cv2.cvtColor(v.astype(np.uint8), cv2.COLOR_HSV2BGR)
        q = np.stack([x0 * s + ox, b[:, 1] * s + oy, x1 * s + ox, (b[:, 1] + b[:, 3]) * s + oy], 1); full = (q[:, 2] - q[:, 0]) * (q[:, 3] - q[:, 1])
        q[:, ::2] = q[:, ::2].clip(0, W); q[:, 1::2] = q[:, 1::2].clip(0, H); wh = q[:, 2:] - q[:, :2]
        q = np.c_[np.zeros(len(q)), (q[:, :2] + q[:, 2:]) / 2, wh][(wh.min(1) > 4) & (wh.prod(1) > .2 * full)]
        lab = np.zeros((100, 5), np.float32); lab[:min(len(q), 100)] = q[:100]
        return torch.from_numpy(im).permute(2, 0, 1), torch.from_numpy(lab)


def losses(net, x, lab, amp=True):
    """YOLOX's own loss. Convolutions run in half precision, box decoding and loss in full precision."""
    h = net.head; O, L, X, Y, S = [], [], [], [], []
    with torch.autocast(x.device.type, dtype=torch.float16, enabled=amp):
        P = []
        for k, f in enumerate(net.backbone(x)):
            f = h.stems[k](f); r = h.reg_convs[k](f); P.append((h.reg_preds[k](r), h.obj_preds[k](r), h.cls_preds[k](h.cls_convs[k](f))))
    for k, p in enumerate(P):
        reg, obj, cls = (z.float() for z in p); L.append(reg.flatten(2).permute(0, 2, 1).clone())
        o, g = h.get_output_and_grid(torch.cat([reg, obj, cls], 1), k, h.strides[k], reg.type())
        O.append(o); X.append(g[:, :, 0]); Y.append(g[:, :, 1]); S.append(torch.full((1, g.shape[1]), float(h.strides[k]), device=x.device))
    return h.get_losses(x, X, Y, S, lab, torch.cat(O, 1), L, dtype=torch.float32)


def train(kind, c):
    torch.manual_seed(c['seed']); torch.backends.cudnn.benchmark = True; dev = 'cuda' if torch.cuda.is_available() else 'cpu'; amp = dev == 'cuda'
    if amp: torch.cuda.empty_cache = lambda: None                      # YOLOX empties the cache for every image, which is slow
    net = build(kind, c['blur'], c['weights'], c.get('name', 'yolox-s')).to(dev).train(); net.head.use_l1 = True
    items = json.load(open(c['items'])); g = np.random.default_rng(c['seed']); B = c['batch']
    order = np.concatenate([np.c_[np.full(len(items), e), g.permutation(len(items))] for e in range(c['epochs'])]); T = min(len(order) // B, c.get('max_steps', 10 ** 9)); order = order[:T * B]
    dl = torch.utils.data.DataLoader(Frames(items, order, c['seed'], tuple(c['hw'])), B, num_workers=c['workers'], pin_memory=amp)
    bn = {id(p) for m in net.modules() if isinstance(m, nn.BatchNorm2d) for p in m.parameters()}; P = list(net.named_parameters())
    no = [p for n, p in P if id(p) in bn or n.endswith('bias')]; yes = [p for n, p in P if not (id(p) in bn or n.endswith('bias'))]
    opt = torch.optim.SGD([dict(params=no, weight_decay=0.), dict(params=yes, weight_decay=5e-4)], lr=0., momentum=.9, nesterov=True)
    ema = copy.deepcopy(net).eval(); sc = torch.amp.GradScaler(dev, enabled=amp); warm = min(500, T // 5); ramp = max(1, round(c['ramp'] * T)); log, acc, t0 = [], [], time.time()
    for i, (x, lab) in enumerate(dl):
        lr = c['lr'] * ((i + 1) / warm if i < warm else .05 + .95 * (1 + math.cos(math.pi * (i - warm) / max(T - warm, 1))) / 2)
        for a in opt.param_groups: a['lr'] = lr
        if kind == 'blur' and i <= ramp:                                # fade the blur in, so that the trained weights can adapt
            for m in net.modules():
                if isinstance(m, BlurConv): m.strength(min(i / ramp, 1.))
        x, lab = x.to(dev, non_blocking=True).float(), lab.to(dev, non_blocking=True); out = losses(net, x, lab, amp); opt.zero_grad(set_to_none=True)
        sc.scale(out[0]).backward(); sc.unscale_(opt); nn.utils.clip_grad_norm_(net.parameters(), 35.); sc.step(opt); sc.update()
        d = .999 * (1 - math.exp(-(i + 1) / 500))
        with torch.no_grad():
            for a, b in zip(ema.state_dict().values(), net.state_dict().values()):
                if a.dtype.is_floating_point: a.lerp_(b, 1 - d)
                else: a.copy_(b)
        acc.append([float(torch.as_tensor(v).detach()) for v in out[:4]]); assert np.isfinite(acc[-1][0]) or amp and len(acc) < 50, f'loss is not finite at step {i}'
        if (i + 1) % c['every'] == 0 or i + 1 == T:
            dt = (time.time() - t0) / (i + 1); m = np.mean(acc, 0); acc = []; log.append([i + 1, *m, dt]); mem = torch.cuda.max_memory_allocated() / 1e9 if amp else 0
            print(f'{kind} step {i+1}/{T} loss {m[0]:.2f} (box {m[1]:.2f}, person {m[2]:.2f}) | {dt:.2f} s/step, {dt * (T - i - 1) / 60:.0f} min left, {mem:.1f} GB', flush=True)
        if (i + 1) % 2000 == 0 or i + 1 == T:
            f = f"{c['out']}/{kind}.pth"; torch.save({'model': {k: v.half().cpu() if v.dtype.is_floating_point else v.cpu() for k, v in ema.state_dict().items()}, 'step': i + 1, 'log': log}, f + '.part'); os.replace(f + '.part', f)
    return ema


def shifts_all(kind, c, net=None):
    """Eight shifted passes on every test frame, saved per video."""
    from concurrent.futures import ThreadPoolExecutor
    from data_lib import canvas, detect, to_image
    from dance_lib import load_dance
    if net is None: net = build(kind, c['blur'], name=c.get('name', 'yolox-s')); net.load_state_dict(torch.load(f"{c['out']}/{kind}.pth", map_location='cpu', weights_only=False)['model'])
    net = net.eval().cuda().half(); net.head.decode_in_inference = False; SH = [(5 * i % 32, 11 * i % 32) for i in range(8)]; t0 = time.time()
    with ThreadPoolExecutor(2) as ex:
        for s in c['videos']:
            f = f"{c['out']}/dets_{kind}_{s}.npz"
            if os.path.exists(f): continue
            q = load_dance(s, c['frames']); rows = []
            for a in range(0, q['n'], 32):
                for t, x in zip(range(a, q['n']), ex.map(lambda p: canvas(p, q['r']), q['img'][a:a + 32])):
                    x = x.cuda().float()
                    for k, d in enumerate(detect(net, torch.stack([torch.roll(x, (dy, dx), (-2, -1)) for dx, dy in SH]))): d = to_image(d, q['r'], *SH[k]); rows.append(np.c_[np.full(len(d), t), np.full(len(d), k), d])
            np.savez_compressed(f + '.part.npz', d=np.concatenate(rows).astype(np.float32)); os.replace(f + '.part.npz', f)
            print(f'{kind} {s}: {q["n"]} frames, {time.time()-t0:.0f}s', flush=True)


if __name__ == '__main__':
    kind, c = sys.argv[1], json.load(open(sys.argv[2])); sys.path.insert(0, c['yolox'])
    done = f"{c['out']}/{kind}.pth"; ready = os.path.exists(done) and torch.load(done, map_location='cpu', weights_only=False)['step'] == c.get('steps_total')
    if not ready: train(kind, c)
    if c['videos']: torch.cuda.empty_cache(); shifts_all(kind, c)
    print(kind, 'finished', flush=True)
