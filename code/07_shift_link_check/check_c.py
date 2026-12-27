"""Check C on DanceTrack. Step 1: python check_c.py table   Step 2: python check_c.py fit"""
import os, sys, time
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from itertools import product
from scipy.optimize import linear_sum_assignment
H = 'E:/Claude/mot-aliasing'; sys.path[:0] = [H + '/nb02', H + '/nb06']
from mot_lib import iou, assign
import dance_lib; dance_lib.DANCE = H + '/nb07/labels'
from dance_lib import VIDEOS as SEQS, load_dance, track
R, OUT = H + '/nb06/kaggle_out/mot_aliasing/results/06_dancetrack', H + '/nb07/out'
MODELS, NAMES = ['yolox-s', 'yolox-m'], ['SORT', 'ByteTrack', 'OC-SORT', 'BoT-SORT']

def center(b): return np.stack([b[:, 0] + b[:, 2] / 2, b[:, 1] + b[:, 3] / 2], 1)
def matches(gt, tr):                                            # unchanged from notebook 05, cell 4
    last, prev, out = {}, {}, []
    for t, ((gi, gb), (ti, tb)) in enumerate(zip(gt, tr)):
        now = {}
        if len(gi) and len(ti):
            s = iou(gb, tb); same = np.array([prev.get(i, -1) for i in gi])[:, None] == np.asarray(ti)[None]
            sc = np.where(s >= .5, 1000. * same + s, 0); r, c = linear_sum_assignment(-sc); ok = sc[r, c] > 0; now = dict(zip(gi[r[ok]], np.asarray(ti)[c[ok]]))
        for i, k in now.items():
            if i in last: out.append((i, t, last[i][1], int(last[i][0] != k)))
            last[i] = (k, t)
        prev = now
    return pd.DataFrame(out, columns=['id', 't', 'tp', 'y'])
def covered(b):
    """Largest share of each box covered by one box standing nearer (lower bottom edge)."""
    lt = np.maximum(b[:, None, :2], b[None, :, :2]); rb = np.minimum(b[:, None, :2] + b[:, None, 2:], b[None, :, :2] + b[None, :, 2:])
    f = np.clip(rb - lt, 0, None).prod(2) / b[:, 2:].prod(1)[:, None]; bot = b[:, 1] + b[:, 3]; return np.where(bot[None] > bot[:, None], f, 0).max(1)
def people(X, L, q):
    T = np.arange(q['n'] + 1); cx, cl = np.searchsorted(X[:, 0], T), np.searchsorted(L[:, 0], T); rows = []
    for t in range(q['n']):
        x, l = X[cx[t]:cx[t + 1]], L[cl[t]:cl[t + 1]]; i, b = q['ids'][t], q['box'][t]; n = len(i)
        if not n: continue
        S, E, U = np.zeros((8, n)), np.full((8, n, 2), np.nan), np.zeros((8, n)); c, h = center(b), b[:, 3:4]
        for k in range(8):
            d = x[x[:, 1] == k, 2:]; g, j = assign(1 - iou(b, d[:, :4]), .5); S[k, g] = d[j, 4]; E[k, g] = (center(d[j, :4]) - c[g]) / h[g]
            if k: d = l[l[:, 1] == k, 2:]; g, j = assign(1 - iou(b, d[:, :4]), .5); U[k, g] = d[j, 4]
        U[0] = S[0]; o = iou(b, b); np.fill_diagonal(o, 0); m = (S > 0).sum(0); bs = np.full(n, np.nan); a = m >= 4
        if a.any(): bs[a] = 100 * np.sqrt(np.nanvar(E[:, a], 0).sum(1))
        rows.append(pd.DataFrame(dict(id=i, t=t, score_sens=S.std(0), light_sens=U.std(0), box_sens=bs, s0=S[0], occ=covered(b), crowd=o.max(0), logh=np.log(b[:, 3]), cx=c[:, 0], cy=c[:, 1], h=b[:, 3])))
    P = pd.concat(rows).sort_values(['id', 't']).reset_index(drop=True); g = P.groupby('id'); ok = g.t.diff() == 1
    P['speed'] = (100 * np.hypot(g.cx.diff(), g.cy.diff()) / P.h).where(ok); P['docc'] = g.occ.diff().abs().where(ok)
    P['missed'] = (P.s0 == 0).astype(float); P['seen'] = P.s0.where(P.s0 > 0); return P
COL = ['score_sens', 'light_sens', 'box_sens', 'seen', 'missed', 'occ', 'docc', 'crowd', 'logh', 'speed']
def job(a):
    model, s = a; q = load_dance(s, 500); z = np.load(f'{R}/dets_{model}_{s}.npz'); X, L = z['shift'].astype(float), z['light'].astype(float); w = np.load(f'{R}/camera_{s}.npz')['w']
    P = people(X, L, q); W = pd.concat([P[['id', 't']], P.groupby('id')[COL].rolling(10, min_periods=1).mean().reset_index(drop=True)], axis=1)
    X0 = X[X[:, 1] == 0]; cut = np.searchsorted(X0[:, 0], np.arange(q['n'] + 1)); D = [X0[cut[t]:cut[t + 1], 2:] for t in range(q['n'])]; gt = list(zip(q['ids'], q['box'])); out = []
    for name in NAMES:
        y = matches(gt, track(name, D, .6, w))
        out.append(y.merge(W, on=['id', 't'], how='left').merge(W.rename(columns={'t': 'tp'}), on=['id', 'tp'], how='left', suffixes=('', '_pre')).assign(model=model, video=s, tracker=name))
    return pd.concat(out)

# ---- regression: unchanged from notebook 05
def logit(X, y, pen, it=30):
    b = np.zeros(X.shape[1])
    for _ in range(it):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30))); d = np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + np.diag(pen), X.T @ (y - p) - pen * b); b += np.clip(d, -3, 3)
        if abs(d).max() < 1e-6: break
    return b
def fit(Z, y, g, cols):
    G = np.eye(g.max() + 1)[g]; return logit(np.c_[Z[cols].to_numpy(), G], y, np.r_[np.ones(len(cols)), np.full(G.shape[1], 1e-3)])[:len(cols)]
def per_video(Z, e, cols, y=None):
    y = e.y.to_numpy(float) if y is None else y; out = []
    for s in SEQS: k = (e.video == s).to_numpy(); out.append(fit(Z[k], y[k], e[k].groupby(['model', 'tracker']).ngroup().to_numpy(), cols))
    return np.array(out)
FLIP = np.random.default_rng(0).choice([-1., 1.], (200000, 25)); BS = np.random.default_rng(0).integers(0, 25, (10000, 25))
def pval(d): return ((abs(FLIP @ d) >= abs(d.sum()) - 1e-9).sum() + 1) / (len(FLIP) + 1)
def summary(B, cols, show, label):
    r = []
    for c in show: b = B[:, cols.index(c)]; ci = np.exp(np.percentile(b[BS].mean(1), [2.5, 97.5])); r.append({'analysis': label, 'predictor': c, 'OR per SD': np.exp(b.mean()), 'CI low': ci[0], 'CI high': ci[1], 'videos above 1': f'{(b > 0).sum()}/25', 'p': pval(b)})
    return r
def ready(E, suffix):
    Z = E[[c + suffix for c in COL]].set_axis(COL, axis=1); nob = Z.box_sens.isna().to_numpy(float); Z = Z.clip(Z.quantile(.001), Z.quantile(.999), axis=1); Z = ((Z - Z.mean()) / Z.std()).fillna(0)
    Z['seen2'], Z['nobox'] = Z.seen ** 2, nob; return Z
GEO = ['occ', 'docc', 'crowd', 'logh', 'speed']; REST = ['box_sens'] + GEO + ['nobox', 'seen', 'seen2', 'missed']; C_COLS = ['score_sens'] + REST

if __name__ == '__main__' and sys.argv[1] == 'table':
    import multiprocessing as mp
    t0 = time.time(); todo = [a for a in product(MODELS, SEQS) if not os.path.exists(f'{OUT}/part_{a[0]}_{a[1]}.pkl')]; todo = todo[:int(sys.argv[2])] if len(sys.argv) > 2 else todo
    with mp.Pool(3) as pool:
        for i, r in enumerate(pool.imap_unordered(job, todo), 1): r.to_pickle(f'{OUT}/part_{r.model.iloc[0]}_{r.video.iloc[0]}.pkl'); print(f'{i}/{len(todo)} {r.model.iloc[0]} {r.video.iloc[0]} {time.time()-t0:.0f}s', flush=True)
if __name__ == '__main__' and sys.argv[1] == 'fit':
    E = pd.concat([pd.read_pickle(f'{OUT}/part_{m}_{s}.pkl') for m, s in product(MODELS, SEQS)], ignore_index=True); E.to_pickle(OUT + '/events.pkl')
    ref = pd.read_csv(R + '/sweep.csv'); ref = ref[(ref.version == 'single') & (abs(ref.tau - .6) < 1e-6)].set_index(['model', 'video', 'tracker']).IDSW.sort_index(); mine = E.groupby(['model', 'video', 'tracker']).y.sum().sort_index()
    print(len(E), 'rows,', E.y.sum(), 'switches | same count as notebook 06 in all', len(ref), 'runs:', bool((mine == ref).all())); assert (mine == ref).all()
    M = E[E.tracker.isin(NAMES[:2])].reset_index(drop=True); O = E[E.tracker.isin(NAMES[2:])].reset_index(drop=True); print('main pairs:', len(M), 'rows,', M.y.sum(), 'switches, after a gap', int(M.y[M.t - M.tp > 1].sum()), '| per video min/median', M.groupby('video').y.sum().min(), M.groupby('video').y.sum().median())
    pre, now = ready(M, '_pre'), ready(M, ''); T = []; B = per_video(pre, M, C_COLS)
    T += summary(B, C_COLS, [c for c in C_COLS if c not in ('nobox', 'seen2')], 'MAIN C: before the gap'); pd.DataFrame(B, columns=C_COLS, index=SEQS).to_csv(OUT + '/video_coefficients.csv')
    a = [c for c in C_COLS if c != 'missed']; T += summary(per_video(now, M, a), a, a[:2], 'A: misses not controlled'); T += summary(per_video(now, M, C_COLS), C_COLS, C_COLS[:2], 'B: misses controlled')
    l = ['light_sens'] + REST; T += summary(per_video(pre, M, l), l, l[:1], 'C, light instead of shift'); b = ['light_sens'] + C_COLS; T += summary(per_video(pre, M, b), b, b[:2], 'C, light and shift together')
    po = ready(O, '_pre'); T += summary(per_video(po, O, C_COLS), C_COLS, C_COLS[:2], 'C, OC-SORT and BoT-SORT')
    for F, Z in ((M, pre), (O, po)):
        for m, n in product(MODELS, sorted(F.tracker.unique())): k = ((F.model == m) & (F.tracker == n)).to_numpy(); T += summary(per_video(Z[k], F[k], C_COLS), C_COLS, C_COLS[:1], f'C, {m}, {n} only')
    T = pd.DataFrame(T); T.to_csv(OUT + '/check_c.csv', index=False); pd.set_option('display.width', 250); pd.set_option('display.max_rows', 99)
    print('correlations of score_sens before the gap:', pre[COL].corr().loc['score_sens'].round(2).to_dict()); print(T.round(4).to_string())
