"""Writes the paper's appendix tables as markdown from paper_numbers.json (saved results of notebooks 01 to 05)."""
import json
d = json.load(open('E:/Claude/mot-aliasing/paper/paper_numbers.json')); N = {'yolox-s': 'S', 'yolox-m': 'M'}; out = []
def m(v, k=1): s = f'{v:.{k}f}'; return s.replace('-', '−') if float(s) else s.replace('-', '')
def pc(v): return ('+' if round(v, 1) > 0 else '') + m(v)
def ci(c, l, h): return f'{pc(c)} ({pc(l)} to {pc(h)})'
def oc(c, l, h): return f'{c:.2f} ({l:.2f} to {h:.2f})'
def T(n, title, note, head, rows): out.append(f'**Table A{n}. {title}** {note}\n\n| ' + ' | '.join(head) + ' |\n|' + '---|' * len(head) + '\n' + '\n'.join('| ' + ' | '.join(map(str, r)) + ' |' for r in rows))
V = {'random shift': 'Random shift', 'single': 'Single', 'box only': 'Box only', 'score only': 'Score only', 'average 2': 'Average of 2', 'average 4': 'Average of 4', 'average 8': 'Average of 8'}
R = {k: v[1:] for k, v in d.items() if isinstance(v[0], list)}
T(1, 'Shift sensitivity by person size.', 'Jitter in % of height, flip rate in %. Heights in network pixels.', ['Detector', 'Shifts', 'Height', 'People', 'Centre jitter', 'Size jitter', 'Flip rate', 'Score spread'],
  [[N[r[0]], {'all 1/4 px': '¼ px', 'whole px only': 'whole px'}[r[1]], r[2].replace('<', 'below ').replace('>', 'above '), r[3], m(r[4], 2), m(r[5], 2), m(r[7], 2), m(r[8], 3)] for r in R['jitter']])
K = {'measured': 'Measured', 'measured+flips': 'Measured, with misses', 'gaussian': 'Gaussian'}; I = {tuple(r[:4]): r for r in R['inject']}; keys = [(a, t, k) for a in N for t in ('SORT', 'ByteTrack') for k in K]
T(2, 'ID switches with jitter added to perfect boxes.', 'Mean of three random draws; columns are multiples of the measured jitter.', ['Detector', 'Tracker', 'Errors', '0', '0.5', '1', '2', '4'], [[N[a], t, K[k]] + [m(I[a, t, k, s][4]) for s in (0., .5, 1., 2., 4.)] for a, t, k in keys])
T(3, 'IDF1 / AssA with jitter added to perfect boxes.', 'Same runs as Table A2, in %.', ['Detector', 'Tracker', 'Errors', '0', '0.5', '1', '2', '4'], [[N[a], t, K[k]] + [f'{m(I[a, t, k, s][7])} / {m(I[a, t, k, s][8])}' for s in (0., .5, 1., 2., 4.)] for a, t, k in keys])
J = {'independent': 'Independent', 'phase x': 'Locked, x', 'phase xy': 'Locked, x and y'}
T(4, 'Independent and position-locked jitter on perfect boxes.', 'Mean of five draws. Without jitter: 316 ID switches for SORT, 339 for ByteTrack.', ['Detector', 'Tracker', 'Jitter', 'Size', 'ID switches', 'Change, % (95% interval)', 'Videos up', 'p', 'IDF1 change'],
  [[N[r[0]], r[1], J[r[2]], f'{r[3]}×', m(r[5]), ci(r[6], r[7], r[8]), r[9], f'{r[10]:.3f}', m(r[11], 2)] for r in R['stats']])
P = [[3.8,2,0,-1.4,12.4,1,10.4],[3.8,1.8,1.8,-.6,11.4,2.4,12.8],[2,1.6,-.2,.2,10.2,.4,9.8],[13.2,5.4,4.6,1.4,9,4.2,9.8],[9.4,0,3.2,3.2,11,-.4,21.8],[4.8,0,3,3.4,11,1.8,10.4],[1,1.8,.2,-.8,7.8,0,7.8],[1,1,.8,-.2,8.6,1.2,8.4],[.4,.2,.4,-.4,4.8,0,7.8],[7.4,3.2,3.4,1,8.4,0,5.6],[1.8,.4,1.8,1.8,19.4,-.6,11.4],[1.4,-1,4.6,1,12,.6,7.4]]
vids = ['02', '04', '05', '09', '10', '11', '13']
T(5, 'Change in ID switches per video at the measured jitter size.', 'Mean of five draws.', ['Detector', 'Tracker', 'Jitter'] + vids, [[N[r[0]], r[1], J[r[2]]] + [pc(v) for v in p] for r, p in zip([r for r in R['stats'] if r[3] == 1], P)])
D = {tuple(r[:4]): r for r in R['video']}; rows = []
for a in N:
    for t in ('SORT', 'ByteTrack'): rows.append([N[a], t] + [f"{D[a, t, 'MOT17-' + v, 'single'][4]:.0f} → {D[a, t, 'MOT17-' + v, 'average 8'][4]:.0f}" for v in vids] + [f"{sum(D[a, t, 'MOT17-' + v, 'single'][4] for v in vids):.0f} → {sum(D[a, t, 'MOT17-' + v, 'average 8'][4] for v in vids):.0f}"])
T(6, 'ID switches per video, single pass → average of 8.', 'Both at threshold 0.6.', ['Detector', 'Tracker'] + vids + ['All'], rows)
T(7, 'Detection quality of each version.', 'Frame-to-frame jitter in % of height, average precision in %.', ['Detector', 'Version', 'Centre jitter', 'Size jitter', 'AP50', 'AP75'], [[N[r[0]], V[r[2]], m(r[3], 2), m(r[4], 2), m(r[5], 2), m(r[6], 2)] for r in R['summary'] if r[1] == 'SORT'])
T(8, 'Tracking results of each version at threshold 0.6.', 'Random shift is the mean of three runs.', ['Pair', 'Version', 'ID switches', 'Change, % (95% interval)', 'Videos down', 'p', 'IDF1', 'HOTA', 'Recall'],
  [[f'{N[r[0]]}, {r[1]}', V[r[2]], m(r[7], 0 if r[7] == int(r[7]) else 1)] + (['–'] * 3 if r[2] == 'single' else [ci(r[8], r[9], r[10]), r[11], f'{r[12]:.3f}']) + [m(r[13]), m(r[14]), m(r[15])] for r in R['summary']])
H = {'same threshold': 'Same threshold', 'single raised': 'Equal recall, single raised', 'version lowered': 'Equal recall, version lowered'}
T(9, 'All versions against the single pass, mean of the four pairs.', 'Random shift is the mean of two runs.', ['Comparison', 'Version', 'Change, % (95% interval)', 'Videos down', 'p'], [[H[r[0]], V[r[1]], ci(r[2], r[3], r[4]), r[5], f'{r[6]:.3f}'] for r in R['matched_all']])
T(10, 'Each pair at equal recall, with the single-pass threshold raised.', 'Random shift is the mean of two runs.', ['Pair', 'Version', 'Threshold, single', 'Recall, %', 'ID switches', 'Change, %', 'Videos down', 'p', 'IDF1 change'],
  [[f'{N[r[2]]}, {r[3]}', V[r[1]], m(r[4], 3), m(r[8]), f'{r[9]:.0f} → {m(r[10], 0 if r[10] == int(r[10]) else 1)}', pc(r[11]), r[12], f'{r[13]:.3f}', m(r[14], 2)] for r in R['matched'] if r[0] == 'single raised'])
W = {'shift': 'Shifts', 'light': 'Light', 'noise': 'Noise', 'single': 'Single'}
T(11, 'Controls for each pair, at equal recall.', 'ID switches: second version → first version. The threshold of the second version is adjusted.', ['Comparison', 'Pair', 'Threshold, second', 'Recall, %', 'ID switches', 'Change, %', 'Videos down', 'p'],
  [[f'{W[r[0]]} vs {W[r[1]].lower()}', f'{N[r[3]]}, {r[4]}', m(r[6], 3), m(r[8]), f'{r[10]:.0f} → {r[9]:.0f}', pc(r[11]), r[12], f'{r[13]:.3f}'] for r in R['ens'] if r[2] == 'reference matched'])
X = {'score_sens': 'Score sensitivity', 'box_sens': 'Box sensitivity', 'flicker': 'Score flicker', 'jitter': 'Box jitter', 'seen': 'Score while seen', 'missed': 'Missed frames', 'score': 'Average score'}
L = lambda s: s.replace('yolox-s', 'YOLOX-S').replace('yolox-m', 'YOLOX-M')
S = lambda s: {'ordinary flicker and jitter, all controls': 'Ordinary flicker and jitter', 'all four together, all controls': 'All four together', 'scene controls, without average score': 'Scene controls only', 'A: seen score, misses not controlled': 'Check A', 'B: seen score and missed frames': 'Check B', 'C: before the gap': 'Check C', 'main test again, nothing dropped': 'Main, no rows dropped'}.get(s) or (L(s) if s.startswith(('yolox', 'C,')) else s[0].upper() + s[1:])
T(12, 'All secondary regressions.', 'Odds ratio per standard deviation. p-values are uncorrected.', ['Model', 'Predictor', 'Odds ratio (95% interval)', 'Videos above 1', 'p'], [[S(r[0]).replace('C, ', 'Check C, '), X[r[1]], oc(r[2], r[3], r[4]), r[5], f'{r[6]:.3f}'] for r in R['secondary'] + R['missed']])
T(13, 'Prediction on the video left out of training.', 'Area under the curve.', ['Predictors'] + vids + ['Mean'], [[r[0][0].upper() + r[0][1:] if r[0][0] != '+' else r[0].replace('+ ', 'Controls + ')] + [f'{v:.3f}' for v in r[1:]] for r in R['auc']])
intro = '## Appendix: full results\n\nThese tables hold the complete results behind the figures. S and M stand for YOLOX-S and YOLOX-M. Video numbers refer to MOT17.\n\n'
open('E:/Claude/mot-aliasing/paper/appendix.md', 'w', encoding='utf8').write(intro + '\n\n'.join(out)); print(len(intro + '\n\n'.join(out)))
