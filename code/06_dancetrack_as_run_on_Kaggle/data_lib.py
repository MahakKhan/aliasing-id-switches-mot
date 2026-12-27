"""MOT17 download and YOLOX detection, shared by all notebooks."""
import os, sys, subprocess, time, configparser, threading
from concurrent.futures import ThreadPoolExecutor
import numpy as np, torch, cv2, torchvision

DATA, URL = '/kaggle/tmp/data', 'https://motchallenge.net/data/MOT17.zip'
SEQS = ['MOT17-02', 'MOT17-04', 'MOT17-05', 'MOT17-09', 'MOT17-10', 'MOT17-11', 'MOT17-13']


def download(seqs=SEQS):
    """One copy of the training images, picked out of MOT17.zip without downloading all of it."""
    from remotezip import RemoteZip
    local, t0 = threading.local(), time.time()

    def wanted(n):
        p = n.split('/')
        return (not n.endswith('/') and 'train' in p and any(x[:8] in seqs and x.endswith('-FRCNN') for x in p)
                and (p[-1] in ('gt.txt', 'seqinfo.ini') or p[-2] == 'img1'))

    def fetch(n):
        p = n.split('/'); dst = os.path.join(DATA, *p[p.index('train') + 1:])
        if os.path.exists(dst): return
        for attempt in range(5):
            try:
                if not hasattr(local, 'z'): local.z = RemoteZip(URL)
                b = local.z.read(n); break
            except Exception:
                if hasattr(local, 'z'): del local.z
                if attempt == 4: raise
                time.sleep(2 ** attempt)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst + '.tmp', 'wb') as f: f.write(b)
        os.replace(dst + '.tmp', dst)
    with RemoteZip(URL) as z: names = [n for n in z.namelist() if wanted(n)]
    with ThreadPoolExecutor(8) as ex:
        for i, _ in enumerate(ex.map(fetch, names)):
            if i % 1000 == 0: print(f'{i}/{len(names)} files, {time.time()-t0:.0f}s')
    print(f'MOT17 ready, {time.time()-t0:.0f}s')


def load_seq(s):
    d = f'{DATA}/{s}-FRCNN'
    c = configparser.ConfigParser(); c.read(d + '/seqinfo.ini'); c = c['Sequence']
    g = np.loadtxt(d + '/gt/gt.txt', delimiter=',')
    n, W, H = int(c['seqLength']), int(c['imWidth']), int(c['imHeight'])
    fr = [g[g[:, 0] == f] for f in range(1, n + 1)]
    ped = [x[(x[:, 7] == 1) & (x[:, 6] == 1)] for x in fr]
    return dict(n=n, W=W, H=H, r=min(800 / H, 1440 / W), dir=d,
                ids=[x[:, 1].astype(int) for x in ped], box=[x[:, 2:6] for x in ped], vis=[x[:, 8] for x in ped],
                ign=[x[np.isin(x[:, 7], [2, 7, 8, 12])][:, 2:6] for x in fr])


def load_model(name):
    if not os.path.exists('/kaggle/tmp/YOLOX'):
        subprocess.run('git clone -q --depth 1 https://github.com/Megvii-BaseDetection/YOLOX /kaggle/tmp/YOLOX', shell=True, check=True)
    if '/kaggle/tmp/YOLOX' not in sys.path: sys.path.insert(0, '/kaggle/tmp/YOLOX')
    from yolox.exp import get_exp
    f = f"/kaggle/tmp/{name.replace('-', '_')}.pth"
    if not os.path.exists(f):
        torch.hub.download_url_to_file('https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/' + os.path.basename(f), f, progress=False)
    m = get_exp(None, name).get_model()
    m.load_state_dict(torch.load(f, map_location='cpu', weights_only=False)['model'])
    m.eval().cuda().half()
    m.head.decode_in_inference = False   # decode in float32: half precision rounds coordinates to 0.5-1 px
    return m


CH, CW, X0, Y0 = 864, 1472, 8, 16         # room for shifts up to 31 px right and down without cropping


def canvas(path, r):
    im = cv2.imread(path)
    im = cv2.resize(im, (round(im.shape[1] * r), round(im.shape[0] * r)), interpolation=cv2.INTER_LINEAR)
    c = np.full((CH, CW, 3), 114, np.uint8); c[Y0:Y0 + im.shape[0], X0:X0 + im.shape[1]] = im
    return torch.from_numpy(c).permute(2, 0, 1)


_grid = {}


@torch.no_grad()
def detect(m, x, conf=.1):
    """Per image an (n,5) array: left, top, width, height in network pixels, score."""
    H, W = x.shape[-2:]
    if (H, W) not in _grid:
        g = torch.cat([torch.stack(torch.meshgrid(torch.arange(W // s), torch.arange(H // s), indexing='xy'), -1).reshape(-1, 2) for s in (8, 16, 32)]).cuda()
        _grid[H, W] = g, torch.cat([torch.full((W // s * (H // s), 1), s) for s in (8, 16, 32)]).cuda()
    g, st = _grid[H, W]
    o = m(x.half()).float()
    c, wh, sc = (o[..., :2] + g) * st, o[..., 2:4].exp() * st, o[..., 4] * o[..., 5]
    res = []
    for i in range(len(o)):
        k = sc[i] > conf; b = torch.cat([c[i][k] - wh[i][k] / 2, c[i][k] + wh[i][k] / 2], 1); s = sc[i][k]
        j = torchvision.ops.nms(b, s, .7); b, s = b[j], s[j]
        res.append(torch.cat([b[:, :2], b[:, 2:] - b[:, :2], s[:, None]], 1).cpu().numpy())
    return res


def to_image(d, r, dx=0., dy=0.):
    d = d.astype(float).copy(); d[:, 0] -= X0 + dx; d[:, 1] -= Y0 + dy; d[:, :4] /= r
    return d
