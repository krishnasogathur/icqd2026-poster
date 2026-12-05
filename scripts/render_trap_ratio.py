"""Schematic: what the trap ratio r = omega_x / omega_z does to a four-ion chain (not a data plot).

Two cases side by side, drawn like the model panel: the chain (ions as Bloch spheres joined by Coulomb
springs, spacing proportional to r^(2/3)) above the red-sideband lines the laser sees.

Run from the repository root:  python3 scripts/render_trap_ratio.py
Writes figures/fig_trap_ratio_schematic.png (printed width 388 mm, transparent).
Numbers come from the production mode calculation (data/four_ion_regimes_20261119/trap_hamiltonian.py):
transverse frequencies nu_m = omega_x sqrt(1 - lambda_m / r^2), omega_x = 40 Gamma. The laser is tuned to the
COM red sideband (detuning -omega_x); the shaded line is a Lorentzian of full width Gamma.
"""
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Rectangle
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'data/four_ion_regimes_20261119'))
from trap_hamiltonian import trap_modes  # noqa: E402

MM = 1 / 25.4
INK, COM, SPEC, LASER, ION, COUL, GREY = '#1b2a3a', '#224e83', '#8d7fb3', '#c0392b', '#3b7cc4', '#2e8b57', '#8a96a3'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 15, 'text.color': INK,
                     'mathtext.fontset': 'cm'})
WX = 40.0
W, H = 388, 70                                              # printed size, mm
HALF, CH = 0.455, 0.40                                      # half-panel width, chain-row height (figure fractions)
R, S0 = 5.6, 18.0                                           # sphere radius, ion spacing at r = 2.1 (mm)


def spring(a, x0, x1, y, n=5, amp=1.7, **kw):
    s = np.linspace(0, 1, 4 * n + 1)
    lead = 0.12
    xs = x0 + (x1 - x0) * (lead + (1 - 2 * lead) * s)
    a.plot(np.r_[x0, xs, x1], np.r_[y, y + amp * np.sin(2 * np.pi * n * s), y], **kw)


def bloch(a, x, y, up):
    a.add_patch(Circle((x, y), R, facecolor='white', edgecolor=INK, lw=2, zorder=3))
    for wdt in (0.45, 1.1):
        a.add_patch(Ellipse((x, y), wdt * R, 2 * R, facecolor='none', edgecolor='#c3cad6', lw=1, zorder=4))
    a.add_patch(Ellipse((x, y), 2 * R, 0.55 * R, facecolor='none', edgecolor=GREY, lw=1.2, ls=(0, (3, 2)), zorder=4))
    a.add_patch(FancyArrowPatch((x, y), (x, y + 0.97 * R * up), arrowstyle='-|>', mutation_scale=12, color=ION,
                                lw=2.1, shrinkA=0, shrinkB=0, zorder=6))
    a.add_patch(Circle((x, y), 0.6, color=INK, zorder=7))


fig = plt.figure(figsize=(W * MM, H * MM))
for col, r in enumerate((2.1, 8.0)):
    nu, _ = trap_modes(r)
    nu = np.sort(nu)[::-1]
    gap = nu[0] - nu[1]
    print(f'r={r}: nu = {np.round(nu, 2)}, nearest gap {gap:.3f} Gamma')
    x0 = 0.03 + 0.5 * col
    # --- chain: spacing proportional to r^(2/3); laser along x (transverse), chain along z
    wmm, hmm = HALF * W, CH * H
    a = fig.add_axes([x0, 1 - CH - 0.02, HALF, CH]); a.set_xlim(0, wmm); a.set_ylim(0, hmm); a.axis('off')
    s = S0 if r < 4 else 34.0                               # icon spacing (true ratio r^(2/3) is 2.4)
    yc = hmm - R - 2.5
    xr = wmm - 8                                            # right end of the chain
    xs = xr - R - np.array([3, 2, 1, 0]) * s
    # laser: uniform illumination of the whole chain, propagating along x
    bl, br = xs[0] - R - 3.5, xs[-1] + R + 3.5
    a.add_patch(Rectangle((bl, 0.4), br - bl, yc + R + 2.5 - 0.4, facecolor=LASER, alpha=0.10, lw=0, zorder=0))
    for xa in np.linspace(bl + 4, br - 4, 6 if r < 4 else 11):
        a.add_patch(FancyArrowPatch((xa, 0.8), (xa, yc - R - 1.6), arrowstyle='-|>', mutation_scale=13, color=LASER,
                                    lw=1.8, alpha=0.85, shrinkA=0, shrinkB=0, zorder=1))
    a.text(bl - 2.5, 4.5, 'laser', color=LASER, ha='right', va='center', fontsize=14)
    for i in range(3):
        spring(a, xs[i] + R, xs[i + 1] - R, yc, n=3 if r < 4 else 7, amp=1.5, color=COUL, lw=2.1, zorder=2,
               solid_joinstyle='round')
    for x, up in zip(xs, (1, -1, 1, 1)):
        bloch(a, x, yc, up)
    a.text(0, hmm - 1, rf'$r={r:g}$', fontsize=20, va='top', ha='left')
    if col == 0:                                            # axes, for reference: chain along z, laser along x
        ox, oy = 3.0, 2.2
        for tip, lab, dx, dy in (((ox + 9, oy), '$z$', 2.2, 0), ((ox, oy + 9), '$x$', 0, 2.4)):
            a.add_patch(FancyArrowPatch((ox, oy), tip, arrowstyle='-|>', mutation_scale=11, color=GREY, lw=1.5,
                                        shrinkA=0, shrinkB=0))
            a.text(tip[0] + dx, tip[1] + dy, lab, color=GREY, ha='center', va='center', fontsize=17)
    # --- red sidebands seen by the laser
    b = fig.add_axes([x0, 0.20, HALF, 0.33])
    b.set_xlim(-43.5, -6); b.set_ylim(0, 1.25)
    for side in ('top', 'right', 'left'):
        b.spines[side].set_visible(False)
    b.set_yticks([])
    b.set_xticks([-40, -30, -20, -10], ['−40', '−30', '−20', '−10'], fontsize=13)
    b.set_xlabel(r'sideband detuning ($\Gamma$)', fontsize=13.5, labelpad=1)
    d = np.linspace(-43.5, -6, 2000)
    b.fill_between(d, 1.0 / (1 + (2 * (d + WX)) ** 2), color=LASER, alpha=0.22, lw=0, zorder=1)
    for m, f in enumerate(nu):
        b.plot([-f, -f], [0, 0.72], color=COM if m == 0 else SPEC, lw=3.2 if m == 0 else 2.4,
               solid_capstyle='butt', zorder=3)
    b.text(-WX, 1.06, 'laser', color=LASER, ha='center', va='bottom', fontsize=13)
    b.text(-WX - 0.9, 0.36, 'COM', color=COM, ha='right', va='center', fontsize=13, fontweight='bold')
    if r < 4:
        b.text(-nu[1:].mean(), 0.86, 'spectator modes', color=SPEC, ha='center', fontsize=13)
        b.annotate('', xy=(-nu[1], 0.36), xytext=(-nu[0], 0.36),
                   arrowprops=dict(arrowstyle='<->', color=INK, lw=1.1, shrinkA=1, shrinkB=1))
        b.text(-(nu[0] + nu[1]) / 2, 0.42, f'{gap:.1f}Γ', ha='center', fontsize=13)
    else:
        b.text(-nu[-1] + 1.2, 0.36, f'spectator modes, nearest {gap:.1f}Γ away', color=SPEC, ha='left', va='center',
               fontsize=13)
fig.savefig(ROOT / 'figures/fig_trap_ratio_schematic.png', dpi=300, transparent=True)
plt.close(fig)
print('wrote fig_trap_ratio_schematic')
