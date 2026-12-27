"""Trackers and metrics for the aliasing pilot. Boxes are (left, top, width, height)."""
import numpy as np
from scipy.optimize import linear_sum_assignment


def iou(a, b):
    a, b = np.asarray(a, float).reshape(-1, 4), np.asarray(b, float).reshape(-1, 4)
    lt = np.maximum(a[:, None, :2], b[None, :, :2])
    rb = np.minimum(a[:, None, :2] + a[:, None, 2:], b[None, :, :2] + b[None, :, 2:])
    inter = np.clip(rb - lt, 0, None).prod(2)
    union = a[:, 2:].prod(1)[:, None] + b[:, 2:].prod(1)[None] - inter
    return inter / np.maximum(union, 1e-9)


def assign(cost, limit):
    """Hungarian matching where leaving a pair unmatched costs `limit`."""
    if cost.size == 0:
        return np.empty(0, int), np.empty(0, int)
    r, c = linear_sum_assignment(np.minimum(cost, limit))
    ok = cost[r, c] < limit
    return r[ok], c[ok]


def rest(n, used):
    m = np.ones(n, bool)
    m[used] = False
    return np.where(m)[0]


class KalmanBank:
    """Constant-velocity Kalman filters for many tracks.
    The noise matrices of SORT and ByteTrack are diagonal, so each of the four box
    parameters is an independent 2-state (position, velocity) filter."""
    F = ('p', 'v', 'pp', 'pv', 'vv')

    def __init__(self):
        for f in self.F:
            setattr(self, f, np.zeros((0, 4)))

    def add(self, z, pp, vv):
        new = dict(p=z, v=np.zeros_like(z), pp=np.broadcast_to(pp, z.shape),
                   pv=np.zeros_like(z), vv=np.broadcast_to(vv, z.shape))
        for f in self.F:
            setattr(self, f, np.concatenate([getattr(self, f), new[f]]))

    def keep(self, m):
        for f in self.F:
            setattr(self, f, getattr(self, f)[m])

    def predict(self, i, qp, qv):
        self.p[i] += self.v[i]
        self.pp[i] += 2 * self.pv[i] + self.vv[i] + qp
        self.pv[i] += self.vv[i]
        self.vv[i] += qv

    def update(self, i, z, r):
        s = self.pp[i] + r
        k1, k2, y = self.pp[i] / s, self.pv[i] / s, z - self.p[i]
        self.p[i] += k1 * y
        self.v[i] += k2 * y
        self.vv[i] -= k2 * self.pv[i]
        self.pv[i] *= 1 - k1
        self.pp[i] *= 1 - k1


class Sort:
    """SORT (Bewley et al. 2016) with its original noise settings."""
    Q_P = np.ones(4)
    Q_V = np.array([.01, .01, 1e-4, 0])
    R = np.array([1., 1, 10, 10])

    def __init__(self, det_thresh=.6, max_age=30, min_hits=3, iou_thresh=.3):
        self.dt, self.max_age, self.min_hits, self.it = det_thresh, max_age, min_hits, iou_thresh
        self.kf, self.frame, self.next = KalmanBank(), 0, 1
        self.id = np.zeros(0, int)
        self.age = np.zeros(0, int)      # frames since last update
        self.streak = np.zeros(0, int)

    @staticmethod
    def z(b):
        return np.stack([b[:, 0] + b[:, 2] / 2, b[:, 1] + b[:, 3] / 2, b[:, 2] * b[:, 3], b[:, 2] / b[:, 3]], 1)

    def boxes(self):
        p = self.kf.p
        w = np.sqrt(np.maximum(p[:, 2] * p[:, 3], 1e-6))
        h = p[:, 2] / w
        return np.stack([p[:, 0] - w / 2, p[:, 1] - h / 2, w, h], 1)

    def step(self, dets, scores):
        self.frame += 1
        dets = dets[scores >= self.dt]
        k = self.kf
        k.v[k.p[:, 2] + k.v[:, 2] <= 0, 2] = 0
        k.predict(slice(None), self.Q_P, self.Q_V)
        self.streak[self.age > 0] = 0
        self.age += 1
        t, d = np.empty(0, int), np.empty(0, int)
        if len(self.id) and len(dets):
            ov = iou(self.boxes(), dets)
            t, d = linear_sum_assignment(-ov)
            ok = ov[t, d] >= self.it
            t, d = t[ok], d[ok]
            k.update(t, self.z(dets[d]), self.R)
            self.age[t] = 0
            self.streak[t] += 1
        new = rest(len(dets), d)
        if len(new):
            k.add(self.z(dets[new]), np.full(4, 10.), np.array([1e4, 1e4, 1e4, 0]))
            self.id = np.r_[self.id, np.arange(self.next, self.next + len(new))]
            self.next += len(new)
            self.age = np.r_[self.age, np.zeros(len(new), int)]
            self.streak = np.r_[self.streak, np.zeros(len(new), int)]
        out = (self.age == 0) & ((self.streak >= self.min_hits) | (self.frame <= self.min_hits))
        res = self.id[out].copy(), self.boxes()[out]
        m = self.age <= self.max_age
        k.keep(m)
        self.id, self.age, self.streak = self.id[m], self.age[m], self.streak[m]
        return res


class ByteTrack:
    """ByteTrack (Zhang et al. 2022): high-score matching, then low-score recovery."""

    def __init__(self, track_thresh=.6, match_thresh=.9, buffer=30):
        self.tt, self.mt, self.buffer = track_thresh, match_thresh, buffer
        self.kf, self.frame, self.next = KalmanBank(), 0, 1
        self.id = np.zeros(0, int)
        self.tracked = np.zeros(0, bool)
        self.active = np.zeros(0, bool)
        self.last = np.zeros(0, int)
        self.start = np.zeros(0, int)

    @staticmethod
    def z(b):
        return np.stack([b[:, 0] + b[:, 2] / 2, b[:, 1] + b[:, 3] / 2, b[:, 2] / b[:, 3], b[:, 3]], 1)

    @staticmethod
    def var(h, pos, asp):
        s = np.repeat((pos * h)[:, None], 4, 1)
        s[:, 2] = asp
        return s ** 2

    def boxes(self):
        p = self.kf.p
        w = p[:, 2] * p[:, 3]
        return np.stack([p[:, 0] - w / 2, p[:, 1] - p[:, 3] / 2, w, p[:, 3]], 1)

    def hit(self, t, b):
        if len(t):
            self.kf.update(t, self.z(b), self.var(self.kf.p[t, 3], 1 / 20, 1e-1))
            self.tracked[t] = self.active[t] = True
            self.last[t] = self.frame

    def filt(self, m):
        self.kf.keep(m)
        for f in ('id', 'tracked', 'active', 'last', 'start'):
            setattr(self, f, getattr(self, f)[m])

    def step(self, dets, scores):
        self.frame += 1
        hi, lo = scores > self.tt, (scores > .1) & (scores < self.tt)
        D, S, L = dets[hi], scores[hi], dets[lo]
        pool, unconf = np.where(self.active)[0], np.where(~self.active)[0]
        self.kf.v[pool[~self.tracked[pool]], 3] = 0
        h = self.kf.p[pool, 3]
        self.kf.predict(pool, self.var(h, 1 / 20, 1e-2), self.var(h, 1 / 160, 1e-5))
        B = self.boxes()
        # 1) all confirmed tracks against high-score boxes, IoU fused with score
        t, d = assign(1 - iou(B[pool], D) * S[None], self.mt)
        self_hits = [(pool[t], D[d])]
        left, D, S = pool[rest(len(pool), t)], D[rest(len(D), d)], S[rest(len(S), d)]
        # 2) still-tracked leftovers against low-score boxes
        left = left[self.tracked[left]]
        t, d = assign(1 - iou(B[left], L), .5)
        self_hits.append((left[t], L[d]))
        self.tracked[left[rest(len(left), t)]] = False
        # 3) one-frame-old tentative tracks against remaining high-score boxes
        t, d = assign(1 - iou(B[unconf], D) * S[None], .7)
        self_hits.append((unconf[t], D[d]))
        dead = unconf[rest(len(unconf), t)]
        keep = rest(len(D), d)
        D, S = D[keep], S[keep]
        for tt, bb in self_hits:
            self.hit(tt, bb)
        m = np.ones(len(self.id), bool)
        m[dead] = False
        m &= self.tracked | (self.frame - self.last <= self.buffer)
        self.filt(m)
        # 4) start new tracks
        D = D[S >= self.tt + .1]
        n = len(D)
        if n:
            z = self.z(D)
            self.kf.add(z, self.var(z[:, 3], 2 / 20, 1e-2), self.var(z[:, 3], 10 / 160, 1e-5))
            self.id = np.r_[self.id, np.arange(self.next, self.next + n)]
            self.next += n
            self.tracked = np.r_[self.tracked, np.ones(n, bool)]
            self.active = np.r_[self.active, np.full(n, self.frame == 1)]
            self.last = np.r_[self.last, np.full(n, self.frame)]
            self.start = np.r_[self.start, np.full(n, self.frame)]
        # 5) drop the younger of near-duplicate tracked/lost pairs
        a, b = np.where(self.tracked)[0], np.where(~self.tracked)[0]
        if len(a) and len(b):
            B = self.boxes()
            m = np.ones(len(self.id), bool)
            for i, j in zip(*np.where(iou(B[a], B[b]) > .85)):
                p, q = a[i], b[j]
                m[q if self.last[p] - self.start[p] > self.last[q] - self.start[q] else p] = False
            self.filt(m)
        out = self.tracked & self.active
        return self.id[out].copy(), self.boxes()[out]


TRACKERS = {'SORT': Sort, 'ByteTrack': ByteTrack}


def run_tracker(name, frames):
    """frames: list of (boxes, scores). Returns list of (ids, boxes)."""
    t = TRACKERS[name]()
    return [t.step(b, s) for b, s in frames]


def evaluate(gt, tr, hota=True):
    """gt, tr: lists of (ids, boxes) per frame. CLEAR/Identity at IoU 0.5, HOTA over
    0.05..0.95, following TrackEval. Returns additive counts; see summarise()."""
    gids = {g: i for i, g in enumerate(np.unique(np.concatenate([x[0] for x in gt])))}
    tids = {t: i for i, t in enumerate(np.unique(np.concatenate([x[0] for x in tr])))}
    G, T = len(gids), len(tids)
    data = [(np.array([gids[i] for i in g[0]], int), np.array([tids[i] for i in t[0]], int),
             iou(g[1], t[1])) for g, t in zip(gt, tr)]
    ng = np.bincount(np.concatenate([d[0] for d in data]), minlength=G).astype(float)
    nt = np.bincount(np.concatenate([d[1] for d in data]), minlength=T).astype(float) if T else np.zeros(0)
    last, prev = np.full(G, -1), np.full(G, -1)
    tp = idsw = 0
    pot, align = np.zeros((G, T)), np.zeros((G, T))
    for g, t, s in data:
        if len(g) and len(t):
            pot[g[:, None], t[None]] += s >= .5
            den = s.sum(0)[None] + s.sum(1)[:, None] - s
            align[g[:, None], t[None]] += np.where(den > 1e-9, s / np.maximum(den, 1e-9), 0)
            score = np.where(s >= .5, 1000. * (prev[g][:, None] == t[None]) + s, 0)
            r, c = linear_sum_assignment(-score)
            ok = score[r, c] > 0
            mg, mt = g[r[ok]], t[c[ok]]
        else:
            mg = mt = np.empty(0, int)
        idsw += int(((last[mg] >= 0) & (last[mg] != mt)).sum())
        prev[:] = -1
        prev[mg] = last[mg] = mt
        tp += len(mg)
    r, c = linear_sum_assignment(-pot)
    out = dict(GT=ng.sum(), PR=nt.sum(), TP=tp, IDSW=idsw, IDTP=pot[r, c].sum(), GT_IDs=G)
    if hota:
        al = np.arange(.05, .99, .05)
        jac = align / np.maximum(ng[:, None] + nt[None] - align, 1e-9)
        m = np.zeros((len(al), G, T))
        for g, t, s in data:
            if len(g) and len(t):
                r, c = linear_sum_assignment(-(jac[g[:, None], t[None]] * s))
                for a, th in enumerate(al):
                    ok = s[r, c] >= th - 1e-9
                    m[a, g[r[ok]], t[c[ok]]] += 1
        htp = m.sum((1, 2))
        ass = (m * m / np.maximum(ng[:, None] + nt[None] - m, 1)).sum((1, 2))
        out.update(HTP=htp, HASS=ass)
    return out


def summarise(parts):
    s = {k: sum(p[k] for p in parts) for k in parts[0]}
    out = dict(IDSW=int(s['IDSW']), MOTA=100 * (s['TP'] - (s['PR'] - s['TP']) - s['IDSW']) / s['GT'],
               IDF1=100 * 2 * s['IDTP'] / (s['GT'] + s['PR']), Recall=100 * s['TP'] / s['GT'])
    if 'HTP' in s:
        A = s['HASS'] / np.maximum(s['HTP'], 1)
        D = s['HTP'] / (s['GT'] + s['PR'] - s['HTP'])
        out.update(HOTA=100 * np.sqrt(A * D).mean(), AssA=100 * A.mean())
    return out


def drop_distractors(tr, ign, gt):
    """MOTChallenge rule: remove tracker boxes matched to distractor people/objects."""
    out = []
    for (ti, tb), ib, (_, gb) in zip(tr, ign, gt):
        keep = np.ones(len(ti), bool)
        if len(ti) and len(ib):
            s = iou(np.concatenate([gb, ib]), tb)
            s[s < .5] = 0
            r, c = linear_sum_assignment(-s)
            keep[c[(s[r, c] > 0) & (r >= len(gb))]] = False
        out.append((ti[keep], tb[keep]))
    return out


# ---------------------------------------------------------------- jitter
def size_bin(h_net):
    """Bins on object height in network-input pixels."""
    return np.digitize(h_net, [64, 128, 256])


BIN_NAMES = ['<64', '64-128', '128-256', '>256']


def jitter_table(B, gt_h, step=1, conf=.1):
    """B: (objects, shifts, 5) boxes+score after undoing the shift, NaN where missed.
    step=4 keeps only whole-pixel shifts. Returns per-object statistics and residuals,
    all box terms as a fraction of object height."""
    X = B[:, :-1][:, ::step].copy()                 # last shift = one full stride (sanity check only)
    X[~(X[..., 4] >= conf)] = np.nan
    det = ~np.isnan(X[..., 4])
    rate = det.mean(1)
    ok = rate >= .5
    X, det, h = X[ok], det[ok], gt_h[ok]
    z = np.stack([X[..., 0] + X[..., 2] / 2, X[..., 1] + X[..., 3] / 2, X[..., 2], X[..., 3]], -1)
    res = (z - np.nanmean(z, 1, keepdims=True)) / h[:, None, None]
    med = np.nanmedian(X[..., :4], 1)
    ious = np.full(det.shape, np.nan)
    for i in range(len(X)):
        ious[i, det[i]] = iou(med[i:i + 1], X[i, det[i], :4])[0]
    return dict(ok=ok, res=res, center=np.sqrt(np.nanvar(res[..., 0], 1) + np.nanvar(res[..., 1], 1)),
                scale=np.sqrt(np.nanvar(res[..., 2], 1) + np.nanvar(res[..., 3], 1)),
                siou=np.nanmean(ious, 1), flip=1 - det.mean(1), conf=np.nanstd(X[..., 4], 1))


class Injector:
    """Draws box noise for clean boxes from the measured residuals of similar-sized objects."""

    def __init__(self, tab, h_net):
        self.pools = []
        b = size_bin(h_net[tab['ok']])
        for k in range(4):
            i = np.where(b == k)[0]
            if len(i) < 10:                          # too few objects: use every size
                i = np.arange(len(b))
            r = tab['res'][i]
            v = ~np.isnan(r[..., 0])
            flat = r[v]
            self.pools.append(dict(flat=flat, L=np.linalg.cholesky(np.cov(flat.T) + 1e-12 * np.eye(4)),
                                   flip=tab['flip'][i]))

    def __call__(self, boxes, h_net, k, mode, rng):
        n = len(boxes)
        e, keep = np.zeros((n, 4)), np.ones(n, bool)
        for b in np.unique(size_bin(h_net)):
            m = size_bin(h_net) == b
            P = self.pools[b]
            if mode == 'gaussian':
                e[m] = rng.standard_normal((m.sum(), 4)) @ P['L'].T
            else:
                e[m] = P['flat'][rng.integers(len(P['flat']), size=m.sum())]
            if mode == 'measured+flips':
                keep[m] = rng.random(m.sum()) >= np.minimum(1, k * P['flip'][rng.integers(len(P['flip']), size=m.sum())])
        e *= k * boxes[:, 3:4]
        w, h = np.maximum(boxes[:, 2] + e[:, 2], 2), np.maximum(boxes[:, 3] + e[:, 3], 2)
        cx, cy = boxes[:, 0] + boxes[:, 2] / 2 + e[:, 0], boxes[:, 1] + boxes[:, 3] / 2 + e[:, 1]
        return np.stack([cx - w / 2, cy - h / 2, w, h], 1)[keep]


# ---------------------------------------------------------------- shift averaging
def fuse(dets, floor=.1):
    """dets: K arrays (n,5) of the same frame seen at K shifts (shift already undone).
    Groups boxes of the same person (at most one per shift), then averages them.
    Returns (averaged detections, 'box only', 'score only'); shift 0 is dets[0]."""
    K, d0 = len(dets), dets[0]
    box, w, first = d0[:, :4] * d0[:, 4:], d0[:, 4].copy(), np.arange(len(d0))
    for d in dets[1:]:
        t, j = assign(1 - iou(box / w[:, None], d[:, :4]), .5)
        box[t] += d[j, :4] * d[j, 4:]; w[t] += d[j, 4]
        n = rest(len(d), j)
        box = np.concatenate([box, d[n, :4] * d[n, 4:]]); w = np.r_[w, d[n, 4]]; first = np.r_[first, np.full(len(n), -1)]
    mean, score = box / w[:, None], w / K                       # a missed shift counts as score 0
    keep, order = [], np.argsort(-score)
    ov = iou(mean, mean)
    for i in order:
        if score[i] >= floor and all(ov[i, k] <= .7 for k in keep): keep.append(i)
    keep = np.array(keep, int)
    has0 = first[keep] >= 0
    b = mean[keep].copy(); b[has0] = d0[first[keep][has0], :4]
    return (np.c_[mean[keep], score[keep]], np.c_[mean[:len(d0)], d0[:, 4]], np.c_[b, score[keep]])


def average_precision(dets, gts, igns, thrs=(.5, .75)):
    """Person AP (101-point). Detections on ignore boxes (barely visible people, distractors) are not counted."""
    S, hit, n = [], [[] for _ in thrs], sum(len(g) for g in gts)
    for d, g, ig in zip(dets, gts, igns):
        d = d[np.argsort(-d[:, 4])]
        s, on_ign = iou(d[:, :4], g), (iou(d[:, :4], ig) >= .5).any(1) if len(ig) else np.zeros(len(d), bool)
        S.append(d[:, 4])
        for a, th in enumerate(thrs):
            free, h = np.ones(len(g), bool), np.zeros(len(d))
            for i in range(len(d)):
                if len(g):
                    j = np.argmax(np.where(free, s[i], -1))
                    if free[j] and s[i, j] >= th: free[j] = False; h[i] = 1; continue
                h[i] = -1 if on_ign[i] else 0
            hit[a].append(h)
    S = np.concatenate(S); o = np.argsort(-S, kind='stable'); out = []
    for h in hit:
        h = np.concatenate(h)[o]; h = h[h >= 0]
        tp = np.cumsum(h); rec, pre = tp / n, tp / np.arange(1, len(h) + 1)
        pre = np.maximum.accumulate(pre[::-1])[::-1]
        ix = np.searchsorted(rec, np.linspace(0, 1, 101)); out.append(100 * np.mean([pre[i] if i < len(pre) else 0 for i in ix]))
    return out


def video_jitter(dets, ids, boxes, vis, conf=.6):
    """Frame-to-frame change of the box error against the (smooth) ground truth, % of height.
    Returns mean centre change and mean size change over matched consecutive frames."""
    prev, C, Z = {}, [], []
    for d, i, b, v in zip(dets, ids, boxes, vis):
        d, m = d[d[:, 4] >= conf], v >= .5
        i, b = i[m], b[m]
        g, k = assign(1 - iou(b, d[:, :4]), .5)
        z = lambda q: np.stack([q[:, 0] + q[:, 2] / 2, q[:, 1] + q[:, 3] / 2, q[:, 2], q[:, 3]], 1)
        e = (z(d[k, :4]) - z(b[g])) / b[g, 3:4]
        cur = dict(zip(i[g], e))
        for t, x in cur.items():
            if t in prev: C.append(np.hypot(*(x - prev[t])[:2])); Z.append(np.hypot(*(x - prev[t])[2:]))
        prev = cur
    return 100 * np.sum(C), 100 * np.sum(Z), len(C)
