"""Independent check: own rebuild of the main predictors with plain loops (one video), a different fitting routine (scipy), planted effects, leave-one-out."""
import sys; PART = sys.argv[1]; sys.argv = ['x', 'none']; sys.path.insert(0, 'E:/Claude/mot-aliasing/nb07')
from check_c import *
from scipy.optimize import minimize
E = pd.read_pickle(OUT + '/events.pkl'); M = E[E.tracker.isin(NAMES[:2])].reset_index(drop=True); pre = ready(M, '_pre'); B = per_video(pre, M, C_COLS); b = B[:, 0]
if PART == 'rebuild':
    # 1. rebuild score_sens_pre and missed_pre by hand for 40 random rows of one run
    def ov(a, b):
        x = max(0, min(a[0]+a[2], b[0]+b[2]) - max(a[0], b[0])); y = max(0, min(a[1]+a[3], b[1]+b[3]) - max(a[1], b[1])); return x*y / (a[2]*a[3] + b[2]*b[3] - x*y)
    s = 'dancetrack0026'; q = load_dance(s, 500); X = np.load(f'{R}/dets_yolox-m_{s}.npz')['shift'].astype(float); K = M[(M.model == 'yolox-m') & (M.video == s)]; K = K.sample(40, random_state=1); memo = {}
    def scores(t):
        if t not in memo:
            out = np.zeros((8, len(q['ids'][t])))
            for k in range(8):
                d = X[(X[:, 0] == t) & (X[:, 1] == k), 2:]; C = np.array([[min(1 - ov(g, r), .5) for r in d] for g in q['box'][t]]).reshape(len(out[0]), len(d))
                for i, j in zip(*linear_sum_assignment(C)):
                    if C[i, j] < .5: out[k, i] = d[j, 4]
            memo[t] = out
        return memo[t]
    err = []
    for r in K.itertuples():
        fr = [t for t in range(r.tp + 1) if r.id in q['ids'][t]][-10:]; v = [scores(t)[:, list(q['ids'][t]).index(r.id)] for t in fr]
        err.append([abs(np.mean([x.std() for x in v]) - r.score_sens_pre), abs(np.mean([x[0] == 0 for x in v]) - r.missed_pre)])
    print('1. hand rebuild, largest error (sensitivity, missed):', np.max(err, 0))
    # 2. another optimiser
    d = 0
    for n, v in enumerate(SEQS):
        k = (M.video == v).to_numpy(); G = np.eye(4)[M[k].groupby(['model', 'tracker']).ngroup()]; A = np.c_[pre[k][C_COLS], G]; y = M.y[k].to_numpy(float); pen = np.r_[np.ones(len(C_COLS)), np.full(4, 1e-3)]
        f = lambda w: (np.logaddexp(0, A @ w).sum() - y @ (A @ w) + .5 * (pen * w * w).sum(), A.T @ (1 / (1 + np.exp(-A @ w)) - y) + pen * w)
        d = max(d, abs(minimize(f, np.zeros(A.shape[1]), jac=True, method='L-BFGS-B', options=dict(maxiter=3000, ftol=1e-14, gtol=1e-7)).x[0] - B[n, 0]))
    print('2. largest coefficient difference with scipy:', d)
if PART[0] == 'p':
    # 3. planted effects: keep everything as fitted, set the true score_sens effect, simulate switches
    rng = np.random.default_rng(0)
    def planted(beta, reps):
        eta = np.zeros(len(M)); 
        for n, v in enumerate(SEQS):
            k = (M.video == v).to_numpy(); g = M[k].groupby(['model', 'tracker']).ngroup().to_numpy(); w = B[n].copy(); w[0] = beta; l = pre[k][C_COLS].to_numpy() @ w
            for j in range(4):
                m = g == j; tgt = max(M.y[k].to_numpy()[m].sum(), .5); lo, hi = -30, 30
                for _ in range(50): c = (lo + hi) / 2; lo, hi = (c, hi) if (1 / (1 + np.exp(-l[m] - c))).sum() < tgt else (lo, c)
                l[m] += c
            eta[k] = l
        p = 1 / (1 + np.exp(-eta)); r = [per_video(pre, M, C_COLS, (rng.random(len(p)) < p).astype(float))[:, 0] for _ in range(reps)]
        return np.exp(np.mean([x.mean() for x in r])), np.mean([pval(x) < .05 for x in r])
    o = float(PART[1:]); e_, w_ = planted(np.log(o), 40); print(f'3. true OR {o}: recovered {e_:.3f}, significant in {100*w_:.0f}% of 40 simulations')
if PART == 'robust':
    # 4. leave one video out; median; weighting by precision-like switch count; one pooled fit
    lo = [(np.exp(np.delete(b, i).mean())) for i in range(25)]; print('4. leave one out OR range:', np.round([min(lo), max(lo)], 3), '| median OR', np.exp(np.median(b)).round(3), '| smallest/largest video', np.exp([b.min(), b.max()]).round(2))
    n = M.groupby('video').y.sum()[SEQS].to_numpy(); print('   weighted by number of switches:', np.exp((b * n).sum() / n.sum()).round(3), '| videos with >= 20 switches:', (n >= 20).sum(), np.exp(b[n >= 20].mean()).round(3))
    g = M.groupby(['video', 'model', 'tracker']).ngroup().to_numpy(); full = np.exp(fit(pre, M.y.to_numpy(float), g, C_COLS)[0]); print('   one pooled fit:', full.round(3))
