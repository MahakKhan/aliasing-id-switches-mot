"""Recomputes the DanceTrack tests from sweep.csv (separate code from notebook 06) and writes the data for the paper's DanceTrack figures."""
import csv, numpy as np, json
from collections import defaultdict
R = 'E:/Claude/mot-aliasing/nb06/kaggle_out/mot_aliasing/results/06_dancetrack/'
S = defaultdict(dict); X = {}
for r in csv.DictReader(open(R + 'sweep.csv')):
    k = (r['model'], r['tracker'], r['version']); t = round(float(r['tau']), 2); v = r['video'][-4:]
    S[k][t, v] = (float(r['IDSW']), float(r['TP']), float(r['GT']), float(r['IDTP']), float(r['PR'])); X[k + (t, v)] = (r['HOTA'], r['AssA'], r['spread'])
V = sorted({v for _, v in S['yolox-s', 'SORT', 'single']}); T = sorted({t for t, _ in S['yolox-s', 'SORT', 'single']}); print(len(V), 'videos', T)
A = {k: np.array([[d[t, v] for v in V] for t in T]) for k, d in S.items()}      # threshold, video, value
rec = lambda a: a[..., 1].sum(-1) / a[..., 2].sum(-1)
def lin(a, t):
    i = min(max(np.searchsorted(T, t) - 1, 0), len(T) - 2); w = (t - T[i]) / (T[i + 1] - T[i]); return a[i] * (1 - w) + a[i + 1] * w
def solve(a, target):       # bisection on the interpolated recall
    lo, hi = T[0], T[-1]
    for _ in range(60):
        m = (lo + hi) / 2; lo, hi = (m, hi) if rec(lin(a, m)) > target else (lo, m)
    return (lo + hi) / 2
def pair(m, n, ref='light', ver='shift'):
    b = lin(A[m, n, ver], .6); a = lin(A[m, n, ref], solve(A[m, n, ref], rec(b))); d = b[:, 0] - a[:, 0]; return 100 * d / a[:, 0].mean(), a, b
rng = np.random.default_rng(7)
def p(d): f = rng.choice([-1., 1.], (200000, len(d))) @ d; return (abs(f) >= abs(d.sum()) - 1e-9).mean()
def boot(d): return np.percentile(d[rng.integers(0, len(d), (20000, len(d)))].mean(1), [2.5, 97.5])
if __name__ == '__main__':
    M = ['yolox-s', 'yolox-m']; G = {'SORT+Byte': ['SORT', 'ByteTrack'], 'OC+BoT': ['OC-SORT', 'BoT-SORT']}
    for ref, ver in (('light', 'shift'), ('single', 'shift'), ('single', 'light')):
        for g, ns in G.items():
            d = np.mean([pair(m, n, ref, ver)[0] for m in M for n in ns], 0); print(ver, 'vs', ref, g, round(d.mean(), 2), boot(d).round(2), (d < 0).sum(), p(d))
    d = np.mean([pair(m, n)[0] for m in M for n in G['SORT+Byte']], 0); loo = [np.delete(d, i).mean() for i in range(25)]
    print('per video', dict(zip(V, d.round(1)))); print('leave one out', round(min(loo), 2), round(max(loo), 2), 'largest p', max(p(np.delete(d, i)) for i in range(25)))
    print('drop the 3 largest', np.sort(d)[3:].mean(), p(np.sort(d)[3:]), 'median', np.median(d))
    for m in M: e = np.mean([pair(m, n)[0] for n in G['SORT+Byte']], 0); print(m, 'main', round(e.mean(), 2), boot(e).round(2), (e < 0).sum(), p(e))
    for m in M: e = np.mean([pair(m, n)[0] for n in sum(G.values(), [])], 0); print(m, 'all4', round(e.mean(), 2), boot(e).round(2), (e < 0).sum(), p(e))
    print('same threshold .6: switches and recall')
    for m in M:
        for n in sum(G.values(), []): print(m, n, [(v, int(lin(A[m, n, v], .6)[:, 0].sum()), round(100 * rec(lin(A[m, n, v], .6)), 1)) for v in ('single', 'light', 'shift')], 'CI shift-light', boot(pair(m, n)[0]).round(1))
    a = A['yolox-s', 'SORT', 'single'][T.index(.6)]; print('recall per video S SORT', dict(zip(V, (100 * a[:, 1] / a[:, 2]).round())))
    w = csv.writer(open('data/dance_curves.csv', 'w', newline='')); w.writerow(['pair', 'version', 'threshold', 'recall', 'idsw'])
    for m in M:
        for n in sum(G.values(), []):
            for v, l in (('single', 'Single'), ('light', 'Light'), ('shift', 'Shifts')):
                for i, t in enumerate(T): w.writerow([f"YOLOX-{m[-1].upper()}, {n}", l, t, round(100 * rec(A[m, n, v][i]), 2), int(A[m, n, v][i][:, 0].sum())])
    json.dump({v: round(float(x), 1) for v, x in zip(V, d)}, open('data/dance_videos.json', 'w'))
