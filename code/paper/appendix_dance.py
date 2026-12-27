"""Appendix tables A14 to A16 (DanceTrack) as markdown, from the raw files of notebook 06."""
import csv; from collections import defaultdict
R = 'E:/Claude/mot-aliasing/nb06/kaggle_out/mot_aliasing/results/06_dancetrack/'; out = []
N = {'yolox-s': 'S', 'yolox-m': 'M'}; W = {'shift': 'Shifts', 'light': 'Light', 'single': 'Single'}
def m(v, k=1): s = f'{float(v):.{k}f}'; return s.replace('-', '−') if float(s) else s.replace('-', '')
def pc(v): return ('+' if round(float(v), 1) > 0 else '') + m(v)
def p(v): return '<0.001' if float(v) < .001 else f'{float(v):.3f}'
def T(n, title, note, head, rows): out.append(f'**Table A{n}. {title}** {note}\n\n| ' + ' | '.join(head) + ' |\n|' + '---|' * len(head) + '\n' + '\n'.join('| ' + ' | '.join(map(str, r)) + ' |' for r in rows))
G = {'SORT and ByteTrack (as on MOT17)': 'SORT, ByteTrack', 'OC-SORT and BoT-SORT': 'OC-SORT, BoT-SORT', 'all four trackers': 'All four'}; H = {'reference matched': 'Second', 'version matched': 'First'}
T(14, 'DanceTrack: all comparisons at equal recall.', 'Means over both detectors. The third column says which version’s threshold is adjusted. The first row is the main test.', ['Comparison', 'Trackers', 'Adjusted', 'Change, % (95% interval)', 'Videos down', 'p'],
  [[f"{W[r['version']]} vs {W[r['vs']].lower()}", G[r['trackers']], H[r['matching']], f"{pc(r['mean change %'])} ({pc(r['CI low'])} to {pc(r['CI high'])})", r['videos down'], p(r['p'])] for r in csv.DictReader(open(R + 'overall.csv'))])
T(15, 'DanceTrack: each pair at equal recall.', 'ID switches: second version → first version. The threshold of the second version is adjusted.', ['Comparison', 'Pair', 'Threshold, second', 'Recall, %', 'ID switches', 'Change, %', 'Videos down', 'p', 'IDF1 change'],
  [[f"{W[r['version']]} vs {W[r['vs']].lower()}", f"{N[r['model']]}, {r['tracker']}", m(r['thr ref'], 3), m(r['recall']), f"{float(r['IDSW ref']):.0f} → {float(r['IDSW version']):.0f}", pc(r['change %']), r['videos down'], p(r['p']), m(r['IDF1 change'], 2)] for r in csv.DictReader(open(R + 'detail.csv')) if r['matching'] == 'reference matched'])
D = defaultdict(list)
for r in csv.DictReader(open(R + 'sweep.csv')):
    if abs(float(r['tau']) - .6) < 1e-6: D[r['model'], r['tracker'], r['version']].append([float(r[k]) for k in ('IDSW', 'TP', 'GT', 'IDTP', 'PR', 'HOTA', 'AssA')])
rows = []
for a in N:
    for t in ('SORT', 'ByteTrack', 'OC-SORT', 'BoT-SORT'):
        for v in ('single', 'light', 'shift'):
            z = D[a, t, v]; s = [sum(c) for c in zip(*z)]; assert len(z) == 25
            rows.append([f'{N[a]}, {t}', {'single': 'Single', 'light': 'Light', 'shift': 'Shifts'}[v], f'{s[0]:.0f}', m(100 * s[1] / s[2]), m(200 * s[3] / (s[2] + s[4])), m(s[5] / 25), m(s[6] / 25)])
T(16, 'DanceTrack: tracking results at threshold 0.6.', 'ID switches, recall and IDF1 over all videos together; HOTA and AssA are means over videos, in %.', ['Pair', 'Version', 'ID switches', 'Recall', 'IDF1', 'HOTA', 'AssA'], rows)
open('appendix_dance.md', 'w', encoding='utf8').write('\n\n'.join(out)); print('\n\n'.join(out))
