"""Render the final single-ion figures for the A0 poster (brief: "Final figure selection").

Run from the repository root:  python3 scripts/render_single_ion.py
Writes figures/fig_single_1d3d.png and fig_single_3dconv.png.
Sizes are the printed size on A0 (column width 388 mm), so font sizes are printed points.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'figures'
REP = ROOT / 'data' / 'dipole_nbar10'
MM = 1 / 25.4
W = 388 * MM

NG = (1, 2, 4, 6, 8)
NG_COL = dict(zip(NG, ['#ab443c', '#946700', '#804e9d', '#197457', '#224e83']))
NG_LS = dict(zip(NG, [':', '--', '-.', '--', '-']))
CONTROL, MULTI, INK = '#3a3a3a', '#e07a1f', '#1b2a3a'
ETAS = (0.05, 0.2, 0.5)

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 16, 'axes.titlesize': 17,
    'axes.labelsize': 17, 'xtick.labelsize': 14, 'ytick.labelsize': 14,
    'legend.fontsize': 14, 'axes.linewidth': 1.1, 'lines.linewidth': 2.3,
    'axes.spines.top': False, 'axes.spines.right': False,
    'text.color': INK, 'axes.labelcolor': INK, 'xtick.color': INK, 'ytick.color': INK,
    'axes.edgecolor': INK, 'axes.grid': True, 'grid.alpha': 0.25,
})


def save(fig, name):
    fig.savefig(OUT / f'{name}.png', dpi=300, transparent=True)
    plt.close(fig)
    print('wrote', name)


# 1. One coolant: 1D vs 3D at eta = 0.05, 0.2, 0.5, NG8, 1,024 trajectories, emission recoil ON
#    (recoil-off runs exist only at eta = 0.5: final_20261120/poster_no_kick_x.csv; swap in when the
#    eta = 0.05 and 0.2 recoil-off runs are available)
d = pd.read_csv(REP / 'ng6_ng8_analysis/poster_eta_scan.csv')
assert (d.N == 1024).all()
fig, ax = plt.subplots(1, 3, figsize=(W, 100 * MM), layout='constrained')
for a, eta in zip(ax, ETAS):
    g = d[np.isclose(d.eta, eta)]
    a.plot(g.Gamma_t, g.one_mode_mean_x, color=CONTROL, label='laser couples to x only')
    a.plot(g.Gamma_t, g.three_mode_mean_x, color=MULTI, label='laser couples to x, y, z')
    a.set_title(f'η = {eta}')
    a.set_xlabel('Γt')
    a.set_xlim(0, 200)
    if eta > 0.05:
        a.set_ylim(0, 10.5)
    g200 = g[np.isclose(g.Gamma_t, 200)]
    print(f'eta {eta} recoil on, T=200: 1D', round(float(g200.one_mode_mean_x.iloc[0]), 2), '3D', round(float(g200.three_mode_mean_x.iloc[0]), 2))
ax[0].set_ylabel(r'$\langle n_x\rangle$')
ax[1].legend(loc='upper right', frameon=False)
save(fig, 'fig_single_1d3d')

# 2. 3D Gaussian-order convergence, x mode, eta = 0.5, emission recoil off, 2,048 matched IDs per
#    order (IDs 0-1023 and 2048-3071), NG8 as comparator. One row:
#    signed % difference of <n_x> and of Var(n_x) from NG8 over time, and the x-mode
#    |<n_x^3>| gap at Gamma t = 200 (demonstrative: points only, no error bars; only NG1 is resolved).
z = np.load(REP / 'nokick_T200_more/matched_2048_NG8/curves.npz')
assert int(z['sample_count']) == 2048
t = z['time']
LOW = (1, 2, 4, 6)
MODE_COL = dict(x='#224e83', y='#e07a1f', z='#197457')
mom = {ng: (z[f'k{ng}'][0, :, 0], z[f'k{ng}'][1, :, 0]) for ng in (*LOW, 8)}   # mean, variance
rel = lambda ng, k: 100 * (mom[ng][k] - mom[8][k]) / mom[8][k]
fig, ax = plt.subplots(1, 3, figsize=(W, 105 * MM), layout='constrained', width_ratios=[1.25, 1.25, 1])
for a, k, lab in zip(ax[:2], (0, 1), (r'$\langle n_x\rangle$', r'$\mathrm{Var}(n_x)$')):
    a.axhline(0, color=NG_COL[8], lw=1.6, label=r'$N_G=8$ (reference)')
    for ng in LOW:
        a.plot(t, rel(ng, k), color=NG_COL[ng], ls=NG_LS[ng], lw=1.8, label=rf'$N_G={ng}$')
    a.set_xlim(0, 200)
    a.set_xlabel('Γt')
    a.set_ylabel(r'diff. from $N_G=8$ (%)')
    a.set_title(lab)
h, l = ax[0].get_legend_handles_labels()
fig.legend(h[1:] + h[:1], l[1:] + l[:1], loc='outside upper center', frameon=False, ncol=5)
pts = pd.read_csv(REP / 'nokick_T200_more/third_moment/points.csv')
sel = pts[(pts['mode'] == 'x') & (pts['Gamma_t'] == 200.0) & (pts['NG'] < 8)].sort_values('NG')
assert tuple(sel['NG']) == LOW
gap = sel['percent_vs_NG8'].abs().to_numpy(); hw = sel['paired_95_half_width_percent'].to_numpy()
a = ax[2]
a.plot(range(len(LOW)), gap, color=MODE_COL['x'], lw=1.6, zorder=1)
for i, (g, h_) in enumerate(zip(gap, hw)):
    a.plot(i, g, marker='o', ms=8, mec=MODE_COL['x'], mew=2, mfc=MODE_COL['x'] if g > h_ else 'white', ls='none', zorder=2)
a.set_xticks(range(len(LOW)), [str(n) for n in LOW]); a.set_xlim(-0.3, len(LOW) - 0.7)
a.set_yscale('log'); a.set_ylim(1, 100); a.set_yticks([1, 3, 10, 30, 100])
a.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f'{v:g}'))
a.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
a.set_xlabel(r'$N_G$')
a.set_ylabel(r'$|$diff.$|$ at $\Gamma t=200$ (%)')
a.set_title(r'$\langle n_x^3\rangle$')
for k, name in ((0, '<n_x>'), (1, 'Var(n_x)')):
    print(name, 'RMS % over 0-200:', {ng: round(float(np.sqrt(np.mean(rel(ng, k) ** 2))), 2) for ng in LOW},
          'max |%|:', {ng: round(float(np.max(abs(rel(ng, k)))), 1) for ng in LOW},
          'at T=200:', {ng: round(float(rel(ng, k)[-1]), 1) for ng in LOW})
print('n3 x gap % at T=200:', dict(zip(LOW, np.round(gap, 1))))
save(fig, 'fig_single_3dconv')
