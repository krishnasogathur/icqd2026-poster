"""Poster-resolution Panel 3 figures (four ions, four transverse modes) from checked-in data.

Run from the repository root:  python3 scripts/render_fourion_spacing.py
Writes figures/fig_panel3_spacing.{png,pdf} and fig_panel3_crossings.{png,pdf}.
Sources: data/four_ion_regimes_20261119 (see four_ion_cooling_note.md).
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FixedLocator, FormatStrFormatter, NullFormatter, NullLocator

ROOT = Path(__file__).resolve().parents[1]
REP = ROOT / 'data' / 'four_ion_regimes_20261119'
OUT = ROOT / 'figures'
OUT.mkdir(parents=True, exist_ok=True)
MM = 1 / 25.4
INK = '#1b2a3a'
NG_COL = {1: '#ab443c', 2: '#946700', 4: '#804e9d', 6: '#197457', 8: '#224e83'}

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 16, 'axes.titlesize': 17, 'axes.labelsize': 17,
    'xtick.labelsize': 14, 'ytick.labelsize': 14, 'legend.fontsize': 14, 'axes.linewidth': 1.1,
    'lines.linewidth': 2.3, 'axes.spines.top': False, 'axes.spines.right': False,
    'text.color': INK, 'axes.labelcolor': INK, 'xtick.color': INK, 'ytick.color': INK, 'axes.edgecolor': INK,
})


def save(fig, name):
    fig.savefig(OUT / f'{name}.png', dpi=300, transparent=True)
    fig.savefig(OUT / f'{name}.pdf', transparent=True)
    plt.close(fig)
    print('wrote', name)


def first_crossing(t, y, level=0.1):
    hits = np.flatnonzero(y <= level)
    return t[hits[0]] if hits.size else np.nan


# ---------------------------------------------------------------- spacing scan
RATIOS = ('2.1', '2.2', '3', '5', '8')
NEAREST_GAP = {'2.1': 4.826, '2.2': 4.371, '3': 2.288, '5': 0.808, '8': 0.314}  # nu_1 - nu_2 in Gamma (note appendix)
cmap = plt.get_cmap('plasma')
RC = {r: cmap(x) for r, x in zip(RATIOS, (0.08, 0.3, 0.52, 0.72, 0.88))}

with np.load(REP / 'equal2_T20/target01_all_ratios.npz') as z:
    ng4 = {r: z[r] for r in RATIOS}
with np.load(REP / 'equal2_T20/COM_matched1024_T20.npz') as z:
    tc, nc = z['times'], z['n']
with np.load(REP / 'equal2_NG6_T20/curves_progress.npz') as z:
    ng6 = {k: z[k] for k in z.files}

cross = {}
for r in RATIOS:
    t = np.arange(len(ng4[r])) / 10
    cross[r] = first_crossing(t, ng4[r])
cross_com = first_crossing(tc, nc)
expected = {'2.1': 8.7, '2.2': 10.0, '3': 11.7, '5': 13.6, '8': 18.1}
assert all(abs(cross[r] - expected[r]) < 1e-9 for r in RATIOS), cross
assert abs(cross_com - 11.02) < 1e-9

# Printed side by side with the crossing-time panel: 250 mm + 5 mm gap + 133 mm = 388 mm column.
fig, a = plt.subplots(figsize=(250 * MM, 112 * MM))
fig.subplots_adjust(left=0.13, right=0.96, bottom=0.17, top=0.9)
for r in RATIOS:
    t = np.arange(len(ng4[r])) / 10
    a.plot(t, ng4[r], color=RC[r], label=f'r = {r}')
a.plot(tc, nc, '--', color='0.2', lw=2.6, label='COM only (ME)')
for r, y in ng6.items():
    t = np.arange(len(y)) / 10
    a.plot(t, y, ls='none', marker='o', mfc='white', mec=RC[r], mew=1.6, ms=7, markevery=max(1, len(t) // 10))
a.plot([], [], ls='none', marker='o', mfc='white', mec='0.35', mew=1.6, ms=7, label=r'$N_G=6$')
a.axhline(0.1, ls=':', color='0.45', lw=1.6)
a.set_yscale('log')
a.yaxis.set_major_locator(FixedLocator([0.02, 0.05, 0.1, 0.2, 0.5, 1, 2]))
a.yaxis.set_major_formatter(FormatStrFormatter('%g'))
a.set_ylim(0.018, 2.5)   # same axis as the N_G panel below (render_fourion_matched.py)
a.set_xlim(0, 20)
a.xaxis.set_major_locator(FixedLocator([0, 5, 10, 15, 20]))
a.set_xlabel('Time  Γt')
a.set_ylabel('Mean COM occupation')
a.set_title(r'$N_G=4$, $M=1024$ per ratio', loc='left', fontsize=16)
a.legend(frameon=False, ncol=2, loc='upper right', fontsize=13, handlelength=1.5, columnspacing=0.9)

save(fig, 'fig_panel3_spacing')

# Time to 0.1 COM phonons vs trap ratio (first saved crossing)
t6 = {r: np.arange(len(y)) / 10 for r, y in ng6.items()}
c6 = {r: first_crossing(t6[r], ng6[r]) for r in ng6}
assert abs(c6['2.1'] - 9.0) < 1e-9 and np.isnan(c6['8']) and abs(t6['8'][-1] - 16.3) < 1e-9, (c6, t6['8'][-1])
fig, a = plt.subplots(figsize=(133 * MM, 112 * MM))
fig.subplots_adjust(left=0.24, right=0.96, bottom=0.17, top=0.9)
rs = [float(r) for r in RATIOS]
a.axhline(cross_com, ls='--', color='0.2', lw=2.2)
a.text(8.3, cross_com + 0.35, 'COM only', ha='right', va='bottom', fontsize=13, color='0.2')
a.scatter(rs, [cross[r] for r in RATIOS], c=[RC[r] for r in RATIOS], s=90, zorder=3)
a.set_xlabel(r'$r=\omega_x/\omega_z$'); a.set_ylabel('Γt to reach 0.1')
a.set_title('Time to 0.1 phonons', loc='left', fontsize=16)
a.set_xlim(1.5, 8.6); a.set_ylim(7.5, 19.5)
save(fig, 'fig_panel3_crossings')
