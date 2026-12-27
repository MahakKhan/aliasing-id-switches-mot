"""DanceTrack data, camera motion, and two more trackers (OC-SORT, BoT-SORT). Boxes are (left, top, width, height)."""
import os, io, time, threading, configparser
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from mot_lib import iou, assign, rest, KalmanBank, Sort, ByteTrack
from scipy.optimize import linear_sum_assignment

DANCE, DANCE_URL = '/kaggle/tmp/dance', 'https://huggingface.co/datasets/noahcao/dancetrack/resolve/main/val.zip'
VIDEOS = ['dancetrack%04d' % i for i in (4, 5, 7, 10, 14, 18, 19, 25, 26, 30, 34, 35, 41, 43, 47, 58, 63, 65, 73, 77, 79, 81, 90, 94, 97)]      # all 25 validation videos


def whole_zip():
    """val.zip in one single download. Thousands of small requests are refused by the server (error 429)."""
    import subprocess, zipfile
    f = DANCE + '_val.zip'
    for attempt in range(10):
        subprocess.run(['curl', '-sSfL', '-C', '-', '-o', f, DANCE_URL])       # -C -: goes on where it stopped
        if os.path.exists(f) and zipfile.is_zipfile(f): return f
        print('download stopped, next try in 60 s', flush=True); time.sleep(60)
    raise RuntimeError('val.zip could not be downloaded')


def download_dance(frames, videos=VIDEOS, workers=16, images=True):
    """The first `frames` images and the labels of each video. A small test picks its files out of val.zip online, the full run downloads it once (4.2 GB)."""
    from remotezip import RemoteZip
    from zipfile import ZipFile
    local, t0 = threading.local(), time.time()

    def wanted(n):
        p = n.split('/')
        return len(p) >= 3 and p[1] in videos and (p[-1] in ('gt.txt', 'seqinfo.ini') or (images and p[-2] == 'img1' and p[-1].endswith('.jpg') and int(p[-1][:-4]) <= frames))

    def fetch(n):
        dst = os.path.join(DANCE, *n.split('/')[1:])
        if os.path.exists(dst): return
        for attempt in range(6):
            try:
                if not hasattr(local, 'z'): local.z = source()
                b = local.z.read(n); break
            except Exception:
                if hasattr(local, 'z'): del local.z
                if attempt == 5: raise
                time.sleep(2 ** attempt)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst + '.tmp', 'wb') as f: f.write(b)
        os.replace(dst + '.tmp', dst)
    with RemoteZip(DANCE_URL) as z: names = [n for n in z.namelist() if wanted(n)]
    big = sum(not os.path.exists(os.path.join(DANCE, *n.split('/')[1:])) for n in names) > 200
    if big: f = whole_zip(); print(f'val.zip downloaded, {os.path.getsize(f)/1e9:.1f} GB, {time.time()-t0:.0f}s', flush=True)
    source = (lambda: ZipFile(f)) if big else (lambda: RemoteZip(DANCE_URL))
    with ThreadPoolExecutor(workers) as ex:
        for i, _ in enumerate(ex.map(fetch, names)):
            if i % 2000 == 0: print(f'{i}/{len(names)} files, {time.time()-t0:.0f}s', flush=True)
    if big: os.remove(f)
    print(f'DanceTrack ready, {len(names)} files, {time.time()-t0:.0f}s')


def load_dance(s, frames):
    d = f'{DANCE}/{s}'; c = configparser.ConfigParser(); c.read(d + '/seqinfo.ini'); c = c['Sequence']
    n, W, H = min(frames, int(c['seqLength'])), int(c['imWidth']), int(c['imHeight'])
    g = np.loadtxt(d + '/gt/gt.txt', delimiter=','); fr = [g[g[:, 0] == f] for f in range(1, n + 1)]
    img = [f'{d}/img1/{f:08d}.jpg' for f in range(1, n + 1)]
    return dict(n=n, W=W, H=H, r=min(800 / H, 1440 / W), img=img, ids=[x[:, 1].astype(int) for x in fr], box=[x[:, 2:6] for x in fr])


class CameraMotion:
    """Frame-to-frame camera motion as in BoT-SORT (sparse optical flow at half size). Returns a 2x3 matrix."""

    def __init__(self): self.prev = None

    def __call__(self, bgr):
        import cv2
        g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY); g = cv2.resize(g, (g.shape[1] // 2, g.shape[0] // 2))
        k = cv2.goodFeaturesToTrack(g, mask=None, maxCorners=1000, qualityLevel=.01, minDistance=1, blockSize=3, useHarrisDetector=False, k=.04)
        prev, self.prev = self.prev, (g, k); M = None
        if prev is not None and prev[1] is not None:
            q, ok, _ = cv2.calcOpticalFlowPyrLK(prev[0], g, prev[1], None); ok = ok.ravel() == 1
            if ok.sum() > 4: M, _ = cv2.estimateAffinePartial2D(prev[1][ok], q[ok], cv2.RANSAC)
        if M is None: return np.eye(2, 3)
        M = M.copy(); M[:, 2] *= 2
        return M


class OCSort(Sort):
    """OC-SORT (Cao et al. 2023) with the authors' default settings (no low-score step)."""

    def __init__(self, det_thresh=.6, max_age=30, min_hits=3, iou_thresh=.3, delta=3, inertia=.2):
        super().__init__(det_thresh, max_age, min_hits, iou_thresh)
        self.delta, self.inertia, self.tr = delta, inertia, []          # tr: per track age, observations, direction, saved filter state

    def _observe(self, i, b, s):
        """Track i is matched to box b. After a gap, the filter is replayed along a straight line between the two observations."""
        k, t = self.kf, self.tr[i]; z = self.z(b[None])
        if t['last'] is not None:
            p = next((t['obs'][t['age'] - d] for d in range(self.delta, 0, -1) if t['age'] - d in t['obs']), t['last'])
            v = (b[:2] + b[2:] / 2) - (p[:2] + p[2:] / 2); t['dir'] = v / (np.hypot(*v) + 1e-6)
        if t['saved'] is not None:
            a0, state, z0 = t['saved']; gap = t['age'] - a0; ii = np.array([i])
            for f in k.F: getattr(k, f)[i] = state[f]
            wh = lambda q: np.array([q[0], q[1], np.sqrt(q[2] * q[3]), np.sqrt(q[2] / q[3])])
            A, B = wh(z0), wh(z[0])
            for j in range(1, gap + 1):
                x, y, w, h = A + (B - A) * j / gap; k.update(ii, np.array([[x, y, w * h, w / h]]), self.R)
                if j < gap: k.predict(ii, self.Q_P, self.Q_V)
            t['saved'] = None
        k.update(np.array([i]), z, self.R)
        t.update(last=b, z=z[0], seen=t['age'], hit=True); t['obs'][t['age']] = b
        self.age[i] = 0; self.streak[i] += 1

    def step(self, dets, scores):
        self.frame += 1; m = scores > self.dt; dets, scores = dets[m], scores[m]; k = self.kf
        k.v[k.p[:, 2] + k.v[:, 2] <= 0, 2] = 0
        k.predict(slice(None), self.Q_P, self.Q_V); self.streak[self.age > 0] = 0; self.age += 1
        for t in self.tr: t['age'] += 1
        n, T = len(dets), len(self.tr); ud, ut = np.arange(n), np.arange(T)
        if n and T:
            ov = iou(dets, self.boxes()); ang = np.zeros((n, T)); c = dets[:, :2] + dets[:, 2:] / 2
            for i, t in enumerate(self.tr):
                if t['last'] is None: continue
                p = next((t['obs'][t['age'] - d] for d in range(self.delta, 0, -1) if t['age'] - d in t['obs']), t['last'])
                u = c - (p[:2] + p[2:] / 2); u = u / (np.hypot(u[:, 0], u[:, 1]) + 1e-6)[:, None]
                ang[:, i] = (np.pi / 2 - np.arccos(np.clip(u @ (t['dir'] if t['dir'] is not None else np.zeros(2)), -1, 1))) / np.pi * self.inertia * scores
            a = ov > self.it
            d, r = np.where(a) if a.sum(1).max() == 1 and a.sum(0).max() == 1 else linear_sum_assignment(-(ov + ang))
            ok = ov[d, r] >= self.it; d, r = d[ok], r[ok]
            for x, y in zip(d, r): self._observe(y, dets[x], scores[x])
            ud, ut = rest(n, d), rest(T, r)
            seen = np.array([i for i in ut if self.tr[i]['last'] is not None], int)
            if len(ud) and len(seen):                                  # second chance: against the last observation of lost tracks
                ov = iou(dets[ud], np.stack([self.tr[i]['last'] for i in seen])); d, r = linear_sum_assignment(-ov); ok = ov[d, r] >= self.it
                for x, y in zip(ud[d[ok]], seen[r[ok]]): self._observe(y, dets[x], scores[x])
                ud, ut = np.setdiff1d(ud, ud[d[ok]]), np.setdiff1d(ut, seen[r[ok]])
        for i in ut:
            t = self.tr[i]
            if t['hit']: t['saved'] = (t['age'] - 1, {f: getattr(k, f)[i].copy() for f in k.F}, t['z'])
            t['hit'] = False
        if len(ud):
            k.add(self.z(dets[ud]), np.full(4, 10.), np.array([1e4, 1e4, 1e4, 0])); N = len(ud)
            self.id = np.r_[self.id, np.arange(self.next, self.next + N)]; self.next += N
            self.age = np.r_[self.age, np.zeros(N, int)]; self.streak = np.r_[self.streak, np.zeros(N, int)]
            self.tr += [dict(age=0, obs={}, last=None, dir=None, saved=None, z=None, hit=False) for _ in range(N)]
        B = self.boxes()
        for i, t in enumerate(self.tr):
            if t['last'] is not None: B[i] = t['last']
            t['obs'] = {a: b for a, b in t['obs'].items() if a > t['age'] - self.delta}
        out = (self.age == 0) & ((self.streak >= self.min_hits) | (self.frame <= self.min_hits)); res = self.id[out].copy(), B[out]
        m = self.age <= self.max_age; k.keep(m); self.id, self.age, self.streak = self.id[m], self.age[m], self.streak[m]
        self.tr = [t for t, x in zip(self.tr, m) if x]
        return res


class BoTSort:
    """BoT-SORT (Aharon et al. 2022) without re-identification: ByteTrack's steps, a filter on width and height, camera-motion correction."""
    G = np.eye(8) + np.eye(8, k=4)

    def __init__(self, track_thresh=.6, match_thresh=.8, buffer=30):
        self.tt, self.mt, self.buffer = track_thresh, match_thresh, buffer
        self.x, self.P, self.frame, self.next = np.zeros((0, 8)), np.zeros((0, 8, 8)), 0, 1
        self.id, self.last, self.start = (np.zeros(0, int) for _ in range(3)); self.tracked, self.active = np.zeros(0, bool), np.zeros(0, bool)

    @staticmethod
    def var(wh, pos, vel):
        a = np.concatenate([wh, wh], 1); return np.concatenate([pos * a, vel * a], 1) ** 2

    def boxes(self): return np.concatenate([self.x[:, :2] - self.x[:, 2:4] / 2, self.x[:, 2:4]], 1)

    def filt(self, m):
        for f in ('x', 'P', 'id', 'last', 'start', 'tracked', 'active'): setattr(self, f, getattr(self, f)[m])

    def hit(self, t, b):
        if not len(t): return
        z = np.concatenate([b[:, :2] + b[:, 2:] / 2, b[:, 2:]], 1); P = self.P[t]
        S = P[:, :4, :4] + self.var(self.x[t, 2:4], 1 / 20, 0)[:, :4, None] * np.eye(4)
        K = np.linalg.solve(S, P[:, :4, :]).transpose(0, 2, 1)
        self.x[t] += np.einsum('nij,nj->ni', K, z - self.x[t, :4]); self.P[t] = P - K @ S @ K.transpose(0, 2, 1)
        self.tracked[t] = self.active[t] = True; self.last[t] = self.frame

    def step(self, dets, scores, warp=None):
        self.frame += 1; hi, lo = scores > self.tt, (scores > .1) & (scores < self.tt); D, S, L = dets[hi], scores[hi], dets[lo]
        pool, unconf = np.where(self.active)[0], np.where(~self.active)[0]
        self.x[pool[~self.tracked[pool]], 6:8] = 0
        Q = self.var(self.x[pool, 2:4], 1 / 20, 1 / 160); self.x[pool] = self.x[pool] @ self.G.T
        self.P[pool] = self.G @ self.P[pool] @ self.G.T + Q[:, :, None] * np.eye(8)
        if warp is not None and len(self.id):
            R = np.kron(np.eye(4), warp[:, :2]); self.x = self.x @ R.T; self.x[:, :2] += warp[:, 2]; self.P = R @ self.P @ R.T
        B = self.boxes(); hits = []
        t, d = assign(1 - iou(B[pool], D) * S[None], self.mt); hits.append((pool[t], D[d]))
        left, k = pool[rest(len(pool), t)], rest(len(D), d); D, S = D[k], S[k]
        left = left[self.tracked[left]]; t, d = assign(1 - iou(B[left], L), .5); hits.append((left[t], L[d])); lost = left[rest(len(left), t)]
        t, d = assign(1 - iou(B[unconf], D) * S[None], .7); hits.append((unconf[t], D[d])); dead = unconf[rest(len(unconf), t)]; k = rest(len(D), d); D, S = D[k], S[k]
        self.tracked[lost] = False
        for t, b in hits: self.hit(t, b)
        m = np.ones(len(self.id), bool); m[dead] = False; m &= self.tracked | (self.frame - self.last <= self.buffer); self.filt(m)
        D = D[S >= self.tt + .1]; n = len(D)
        if n:
            self.x = np.r_[self.x, np.c_[D[:, :2] + D[:, 2:] / 2, D[:, 2:], np.zeros((n, 4))]]; self.P = np.r_[self.P, self.var(D[:, 2:], 2 / 20, 10 / 160)[:, :, None] * np.eye(8)]
            self.id = np.r_[self.id, np.arange(self.next, self.next + n)]; self.next += n
            self.last, self.start = np.r_[self.last, np.full(n, self.frame)], np.r_[self.start, np.full(n, self.frame)]
            self.tracked, self.active = np.r_[self.tracked, np.ones(n, bool)], np.r_[self.active, np.full(n, self.frame == 1)]
        a, b = np.where(self.tracked)[0], np.where(~self.tracked)[0]
        if len(a) and len(b):
            B = self.boxes(); m = np.ones(len(self.id), bool)
            for i, j in zip(*np.where(iou(B[a], B[b]) > .85)):
                p, q = a[i], b[j]; m[q if self.last[p] - self.start[p] > self.last[q] - self.start[q] else p] = False
            self.filt(m)
        return self.id[self.tracked].copy(), self.boxes()[self.tracked]


def track(name, D, tau, warps):
    """Runs one tracker over a video. D: one (n,5) array of boxes and scores per frame."""
    t = {'SORT': lambda: Sort(det_thresh=tau), 'ByteTrack': lambda: ByteTrack(track_thresh=tau), 'OC-SORT': lambda: OCSort(det_thresh=tau), 'BoT-SORT': lambda: BoTSort(track_thresh=tau)}[name]()
    return [t.step(d[:, :4], d[:, 4], w) if name == 'BoT-SORT' else t.step(d[:, :4], d[:, 4]) for d, w in zip(D, warps)]
