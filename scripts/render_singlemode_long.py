"""One ion, one mode, long time (Gamma t <= 200), emission recoil on: N_G = 6, M = 1024 against the master equation.

Run from the repository root:  python3 scripts/render_singlemode_long.py
Reads data/dipole_nbar10/poster_singlemode/recoil_on_T200/comparison.csv (pooled moments; reference.py is the
master-equation solver). Writes figures/fig_singlemode_long.png, printed 190 mm x 75 mm.
# Methods:
# 1. Mean occupation for N_G = 6 and the master-equation reference are read as published (pooled moments).
# 2. Both curves are drawn for each eta; nothing else is computed.
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MM = 1 / 25.4
INK = '#1b2a3a'
COL = {0.05: '#224e83', 0.2: '#197457', 0.5: '#ab443c'}
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 16, 'axes.titlesize': 17,
    'axes.labelsize': 17, 'xtick.labelsize': 14, 'ytick.labelsize': 14,
    'legend.fontsize': 14, 'mathtext.fontset': 'cm', 'axes.linewidth': 1.1, 'lines.linewidth': 2.6,
    'axes.spines.top': False, 'axes.spines.right': False,
    'text.color': INK, 'axes.labelcolor': INK, 'xtick.color': INK, 'ytick.color': INK,
    'axes.edgecolor': INK, 'axes.grid': True, 'grid.alpha': 0.25,
})
d = pd.read_csv(ROOT / 'data/dipole_nbar10/poster_singlemode/recoil_on_T200/comparison.csv')
fig, ax = plt.subplots(figsize=(190 * MM, 75 * MM), layout='constrained')
for eta, g in d.groupby('eta'):
    ax.plot(g.Gamma_t, g.NG6_mean, color=COL[eta], label=f'η = {eta:g}')
    ax.plot(g.Gamma_t, g.reference_mean, color='black', ls=(0, (2, 1.5)), lw=2.0, zorder=5)
ax.plot([], [], color='black', ls=(0, (2, 1.5)), lw=2.0, label='master eq.')
ax.set(xlabel='Γt', ylabel=r'$\langle n\rangle$', xlim=(0, 200), ylim=(0, None))
ax.legend(frameon=False, loc='center right', ncol=2, handlelength=1.4, labelspacing=0.25, columnspacing=1.0,
          bbox_to_anchor=(1.0, 0.6))
fig.savefig(ROOT / 'figures/fig_singlemode_long.png', dpi=300, transparent=True)
print('wrote fig_singlemode_long')
