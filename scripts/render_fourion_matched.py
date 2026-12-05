"""Four ions, four modes, r = 2.1, eta = 0.5, emission recoil off, Gamma t <= 20: convergence with N_G.

Run from the repository root:  python3 scripts/render_fourion_matched.py
Reads data/ada_matched_20261205/four_curves.csv (N_G = 1, 2, 4, 6 on trajectory IDs 0-1023).
Writes figures/fig_fourion_matched.png, printed 388 mm x 84 mm.
# Methods:
# 1. Mean COM occupation per N_G is read as published, each pooled over the same 1,024 trajectories.
# 2. Left: the four N_G curves on a log axis.
# 3. Right: absolute difference of N_G = 1, 2, 4 from N_G = 6 on a log axis. The dashed green line is the
#    N_G = 6 occupation itself, for scale.
"""
from pathlib import Path
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; MM = 1/25.4; INK = '#1b2a3a'
NG_COL = {1: '#ab443c', 2: '#946700', 4: '#804e9d', 6: '#197457'}; DASH = (0, (2, 1.5))
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 16, 'axes.titlesize': 17, 'axes.labelsize': 17,
    'xtick.labelsize': 14, 'ytick.labelsize': 13, 'legend.fontsize': 14, 'axes.linewidth': 1.1,
    'lines.linewidth': 2.2, 'axes.spines.top': False, 'axes.spines.right': False,
    'text.color': INK, 'axes.labelcolor': INK, 'xtick.color': INK, 'ytick.color': INK,
    'axes.edgecolor': INK, 'axes.grid': True, 'grid.alpha': 0.25, 'mathtext.fontset': 'cm'})
n = pd.read_csv(ROOT / 'data/ada_matched_20261205/four_curves.csv'); t = n['T'].values
fig, (a, c) = plt.subplots(1, 2, figsize=(388*MM, 84*MM), layout='constrained', gridspec_kw={'width_ratios': [1.25, 1]})
for ng in (1, 2, 4, 6):
    a.plot(t, n[f'NG{ng}_mean'], color=NG_COL[ng], label=f'$N_G={ng}$')
for ng in (1, 2, 4):
    c.plot(t[1:], np.abs(n[f'NG{ng}_mean'] - n['NG6_mean'])[1:], color=NG_COL[ng], lw=1.9)
c.plot(t, n['NG6_mean'], color=NG_COL[6], lw=1.4, ls=(0, (4, 2)), alpha=0.8)
c.text(19.6, 0.055, r'$\langle n_{\mathrm{COM}}\rangle$, $N_G=6$', ha='right', va='bottom', fontsize=13, color=NG_COL[6])
a.set(yscale='log', ylim=(0.018, 2.5), xlim=(0, 20), xlabel='Γt', ylabel=r'$\langle n_{\mathrm{COM}}\rangle$')   # same axis as render_fourion.py
a.set_yticks([0.02, 0.05, 0.1, 0.2, 0.5, 1, 2]); a.set_yticklabels(['0.02', '0.05', '0.1', '0.2', '0.5', '1', '2'])
a.set_xticks([0, 5, 10, 15, 20]); c.set_xticks([0, 5, 10, 15, 20])
a.legend(frameon=False, ncol=2, loc='upper right', handlelength=1.5, labelspacing=0.25, columnspacing=1.0, borderaxespad=0.1)
c.set(xlim=(0, 20), xlabel='Γt', yscale='log', ylim=(1e-3, 2.5)); c.set_ylabel(r'$|\,$difference from $N_G=6\,|$', fontsize=15)
fig.savefig(ROOT / 'figures/fig_fourion_matched.png', dpi=300, transparent=True)
print('wrote fig_fourion_matched')
