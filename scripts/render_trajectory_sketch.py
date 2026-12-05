"""Illustrative sketch (not data) for the method panel: one trajectory, a batch, the ensemble mean.

Run from the repository root:  python3 scripts/render_trajectory_sketch.py
Writes figures/fig_methods_schematic.{png,pdf}, which render_method_panel.py places under the equations.
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'figures'
OUT.mkdir(parents=True, exist_ok=True)
MM = 1 / 25.4

# Poster-wide palette ---------------------------------------------------------
NG = (1, 2, 4, 6, 8)
NG_COL = dict(zip(NG, ['#ab443c', '#946700', '#804e9d', '#197457', '#224e83']))
NG_LS = dict(zip(NG, [':', '--', '-.', '--', '-']))
CONTROL = '#3a3a3a'     # single-mode / COM-only control arm
MULTI = '#e07a1f'       # multimode arm
INK = '#1b2a3a'
BAND = '#7d9dbd'

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 22, 'axes.titlesize': 24,
    'axes.labelsize': 24, 'xtick.labelsize': 20, 'ytick.labelsize': 20,
    'legend.fontsize': 20, 'axes.linewidth': 1.4, 'lines.linewidth': 3.0,
    'xtick.major.width': 1.4, 'ytick.major.width': 1.4,
    'xtick.major.size': 6, 'ytick.major.size': 6,
    'axes.spines.top': False, 'axes.spines.right': False,
    'text.color': INK, 'axes.labelcolor': INK, 'xtick.color': INK, 'ytick.color': INK,
    'axes.edgecolor': INK, 'savefig.dpi': 300,
})


def save(fig, name):
    fig.savefig(OUT / f'{name}.png', dpi=300, transparent=True)
    fig.savefig(OUT / f'{name}.pdf', transparent=True)
    plt.close(fig)
    print('wrote', name)


# Methods schematic: one trajectory → stack → ensemble ---------------------------
rng = np.random.default_rng(7)
fig = plt.figure(figsize=(380 * MM, 120 * MM))
axs = [fig.add_axes([.03, .2, .29, .62]), fig.add_axes([.39, .2, .26, .62]), fig.add_axes([.72, .2, .26, .62])]
def traj(seed, T=40, n0=10.):
    r = np.random.default_rng(seed)
    tt = np.linspace(0, T, 800); y = np.empty_like(tt); n = n0; jumps = []
    nxt = r.exponential(9)
    for i, x in enumerate(tt):
        if x > nxt:
            n = max(n - r.uniform(1.2, 2.6), .3); jumps.append(x); nxt = x + r.exponential(9)
        n = n - 0.012 * n * (tt[1] - tt[0]) * 4
        y[i] = n + .25 * np.sin(1.3 * x + seed)
    return tt, y, jumps
tt, y, j = traj(3)
while len(j) != 2:
    tt, y, j = traj(int(rng.integers(1000)))
axs[0].plot(tt, y, color=INK)
for x in j:
    axs[0].axvline(x, color=MULTI, ls='--', lw=2)
    axs[0].text(x + .6, y.max() * .72, 'jump', color=MULTI, fontsize=18)
axs[0].set_title('1 · One trajectory', loc='left')
axs[0].set_xlabel('Γt'); axs[0].set_ylabel(r'$\langle n\rangle_i$')
cols = plt.cm.Blues(np.linspace(.35, .9, 14))
for k in range(14):
    tt, y, _ = traj(100 + k)
    axs[1].plot(tt, y + 0 * k, color=cols[k], lw=1.6, alpha=.9)
axs[1].set_title('2 · Batch on GPU', loc='left')
axs[1].set_xlabel('Γt')
allY = np.array([traj(500 + k)[1] for k in range(400)])
mu = allY.mean(0); sd = allY.std(0)
axs[2].fill_between(tt, mu - sd, mu + sd, color=BAND, alpha=.4, lw=0, label='spread')
axs[2].plot(tt, mu, color=NG_COL[8], label='mean')
axs[2].set_title('3 · Ensemble', loc='left')
axs[2].set_xlabel('Γt'); axs[2].legend(frameon=False, loc='upper right', fontsize=18)
for A in axs:
    A.set_xticks([]); A.set_yticks([])
for x0 in (.335, .665):
    fig.add_artist(FancyArrowPatch((x0, .5), (x0 + .04, .5), transform=fig.transFigure,
                                   arrowstyle='-|>', mutation_scale=40, color=INK, lw=3))
save(fig, 'fig_methods_schematic')

# Trim the empty margins (20 px kept around the drawing) so the sketch sits tight under the equations.
from PIL import Image
im = Image.open(OUT / 'fig_methods_schematic.png')
x0, y0, x1, y1 = im.split()[-1].getbbox()
im.crop((max(x0 - 20, 0), max(y0 - 20, 0), min(x1 + 20, im.width), min(y1 + 20, im.height))).save(OUT / 'fig_methods_schematic.png')
