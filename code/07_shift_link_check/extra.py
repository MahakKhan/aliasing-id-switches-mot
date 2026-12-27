"""Extra checks, decided AFTER seeing the main result (exploratory)."""
import sys; sys.argv = ['x', 'none']; sys.path.insert(0, 'E:/Claude/mot-aliasing/nb07')
from check_c import *
def last(a):
    m, s = a; q = load_dance(s, 500); X = np.load(f'{R}/dets_{m}_{s}.npz')['shift'].astype(float); X = X[X[:, 1] == 0]; cut = np.searchsorted(X[:, 0], np.arange(q['n'] + 1)); r = []
    for t in range(q['n']):
        d = X[cut[t]:cut[t + 1], 2:]; v = np.zeros(len(q['ids'][t])); g, j = assign(1 - iou(q['box'][t], d[:, :4]), .5); v[g] = d[j, 4]; r.append(pd.DataFrame(dict(id=q['ids'][t], tp=t, last=v)))
    return pd.concat(r).assign(model=m, video=s)
if __name__ == '__main__':
    import multiprocessing as mp
    with mp.Pool(2) as p: Lt = pd.concat(p.map(last, list(product(MODELS, SEQS))))
    E = pd.read_pickle(OUT + '/events.pkl'); M = E[E.tracker.isin(NAMES[:2])].reset_index(drop=True).merge(Lt, on=['model', 'video', 'id', 'tp'], how='left'); Z = ready(M, '_pre'); T = []
    Z['seen3'] = Z.seen ** 3; l = M['last']; Z['last'] = (l - l.mean()) / l.std(); Z['last2'] = Z['last'] ** 2; Z['last3'] = Z['last'] ** 3
    c = C_COLS + ['seen3']; T += summary(per_video(Z, M, c), c, c[:1], 'C + cubic score'); c = C_COLS + ['seen3', 'last', 'last2', 'last3']; T += summary(per_video(Z, M, c), c, c[:1], 'C + cubic score + score in the last frame')
    gap = (M.t - M.tp > 1).to_numpy(); print('gap rows', gap.sum(), 'switches in them', M.y[gap].sum(), 'missing last', l.isna().sum())
    for lab, c in (('', C_COLS), (' + last frame', c)):
        T += summary(per_video(Z, M, c, gap.astype(float)), c, c[:1], 'outcome: person is lost' + lab); T += summary(per_video(Z[gap], M[gap], c), c, c[:1], 'switch, only among people who were lost' + lab)
    T = pd.DataFrame(T); T.to_csv(OUT + '/extra.csv', index=False); print(T.round(4).to_string())
