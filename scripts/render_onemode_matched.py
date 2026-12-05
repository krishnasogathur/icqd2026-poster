"""One ion, one mode, eta = 0.5, emission recoil off, Gamma t <= 50: N_G = 1, 2, 4, 6 against QuTiP.

Run from the repository root:  python3 scripts/render_onemode_matched.py
Reads data/ada_matched_20261205/one_curves.csv (1,024 matched trajectories per N_G; the QuTiP reference
evolves the same initial mixture). Writes figures/fig_onemode_matched.png, printed 388 mm x 150 mm.
# Methods:
# 1. Mean and variance of n per N_G are read as published (pooled over 1,024 matched trajectories).
# 2. Top row: mean and variance with the QuTiP master-equation curve (dashed).
# 3. Bottom row: signed relative error, 100 (N_G - QuTiP) / QuTiP, at each saved time (no smoothing).
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MM = 1 / 25.4
INK = '#1b2a3a'
NG_COL = {1: '#ab443c', 2: '#946700', 4: '#804e9d', 6: '#197457'}
DASH = (0, (2, 1.5))
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 16, 'axes.titlesize': 17,
    'axes.labelsize': 17, 'xtick.labelsize': 14, 'ytick.labelsize': 14,
    'legend.fontsize': 14, 'axes.linewidth': 1.1, 'lines.linewidth': 2.2,
    'axes.spines.top': False, 'axes.spines.right': False,
    'text.color': INK, 'axes.labelcolor': INK, 'xtick.color': INK, 'ytick.color': INK,
    'axes.edgecolor': INK, 'axes.grid': True, 'grid.alpha': 0.25, 'mathtext.fontset': 'cm',
})
d = pd.read_csv(ROOT / 'data/ada_matched_20261205/one_curves.csv')
fig, ax = plt.subplots(2, 2, figsize=(388 * MM, 150 * MM), layout='constrained', sharex='col',
                       gridspec_kw={'height_ratios': [1.55, 1]})
for j, (key, sym) in enumerate((('mean', r'$\langle n\rangle$'), ('variance', r'$\mathrm{Var}(n)$'))):
    a, b = ax[0, j], ax[1, j]
    ref = d[f'reference_{key}']
    for ng, c in NG_COL.items():
        a.plot(d['T'], d[f'NG{ng}_{key}'], color=c, label=f'$N_G={ng}$')
        b.plot(d['T'], 100 * (d[f'NG{ng}_{key}'] - ref) / ref, color=c, lw=1.8)
    a.plot(d['T'], ref, color='black', ls=DASH, lw=2.0, zorder=5, label='QuTiP')
    b.axhline(0, color='black', ls=DASH, lw=1.6, zorder=5)
    a.set_ylabel(sym)
    b.set_ylabel('error vs QuTiP (%)')
    b.set(xlabel='Γt', xlim=(0, 50), xticks=(0, 10, 20, 30, 40, 50))
ax[0, 1].legend(frameon=False, loc='upper right', ncol=2, handlelength=1.6, labelspacing=0.25,
                columnspacing=1.2, borderaxespad=0.1)
fig.align_ylabels(ax[:, 0]); fig.align_ylabels(ax[:, 1])
end = d.iloc[-1]
for ng in NG_COL:
    print(ng, 'max |err| %%: mean %.2f  var %.2f' % (
        (100 * (d[f'NG{ng}_mean'] - d.reference_mean) / d.reference_mean).abs().max(),
        (100 * (d[f'NG{ng}_variance'] - d.reference_variance) / d.reference_variance).abs().max()),
        ' end: %.2f %.2f' % (100 * (end[f'NG{ng}_mean'] / end.reference_mean - 1), 100 * (end[f'NG{ng}_variance'] / end.reference_variance - 1)))
fig.savefig(ROOT / 'figures/fig_onemode_matched.png', dpi=300, transparent=True)
print('wrote fig_onemode_matched')
