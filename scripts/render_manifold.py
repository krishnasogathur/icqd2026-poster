"""Schematic of the TDVP projection (after Hackl et al., SciPost Phys. 9, 048 (2020), Fig. 3, simplified).

Curved variational manifold M, tangent plane at |psi>, the generator -i H_eff |psi> leaving the
manifold, and its orthogonal projection onto the tangent plane, which is the TDVP velocity.
Run from the repository root:  python3 scripts/render_manifold.py  ->  figures/fig_manifold.png
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch
from mpl_toolkits.mplot3d import proj3d

OUT = Path(__file__).resolve().parents[1] / 'figures'
MM = 1 / 25.4
INK, BLUE, RED, GREY = '#1b2a3a', '#3b7cc4', '#c0392b', '#7d8a99'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 24, 'mathtext.fontset': 'dejavusans'})

f = lambda x, y: 0.32 * x ** 2 - 0.22 * y ** 2 + 0.1 * x * y          # manifold height
fx = lambda x, y: 0.64 * x + 0.1 * y
fy = lambda x, y: -0.44 * y + 0.1 * x

fig = plt.figure(figsize=(200 * MM, 125 * MM))
ax = fig.add_axes([-0.12, -0.25, 1.24, 1.45], projection='3d')
ax.set_axis_off()
ax.patch.set_alpha(0)
ax.view_init(elev=24, azim=-58)

u = np.linspace(-1.6, 1.6, 60)
X, Y = np.meshgrid(u, u)
ax.plot_surface(X, Y, f(X, Y), color='#dbe8f6', alpha=0.85, linewidth=0, shade=False, antialiased=True)
for c in np.linspace(-1.6, 1.6, 9):                                     # light coordinate lines
    ax.plot(u, np.full_like(u, c), f(u, c), color='#9fb3c8', lw=0.6)
    ax.plot(np.full_like(u, c), u, f(c, u), color='#9fb3c8', lw=0.6)

p = np.array([0.15, -0.2])
P = np.array([*p, f(*p)])
e1 = np.array([1, 0, fx(*p)]); e2 = np.array([0, 1, fy(*p)])
n = np.cross(e1, e2); n /= np.linalg.norm(n)

s = 0.75                                                                 # tangent plane patch
corners = [P + a * e1 + b * e2 for a, b in ((-s, -s), (s, -s), (s, s), (-s, s))]

v = 0.95 * e1 / np.linalg.norm(e1) + 0.35 * e2 / np.linalg.norm(e2) + 0.9 * n   # -i H_eff |psi>
vt = v - (v @ n) * n                                                     # projection onto T_psi M

tt = np.linspace(-1.1, 1.0, 80)                                          # trajectory on M, tangent to vt
d = vt[:2] / np.linalg.norm(vt[:2])
curve = p[None] + tt[:, None] * d[None] + 0.08 * tt[:, None] ** 2 * np.array([-d[1], d[0]])


def fxy(q):   # 3D point -> figure fraction
    x, y, _ = proj3d.proj_transform(*q, ax.get_proj())
    return fig.transFigure.inverted().transform(ax.transData.transform((x, y)))


def arrow(a, b, **kw):
    fig.add_artist(FancyArrowPatch(fxy(a), fxy(b), transform=fig.transFigure, mutation_scale=26,
                                   arrowstyle='-|>', shrinkA=0, shrinkB=0, zorder=20, **kw))


def label(q, text, dx=0, dy=0, **kw):
    x, y = fxy(q)
    fig.text(x + dx, y + dy, text, zorder=30, **kw)


ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.5, 1.5); ax.set_zlim(-0.6, 1.2)
ax.set_box_aspect((1.6, 1.6, 0.95))
fig.canvas.draw()
from matplotlib.patches import Polygon
fig.add_artist(Polygon([fxy(c) for c in corners], closed=True, transform=fig.transFigure,
                       facecolor='#fbe9c8', edgecolor='#d9962b', lw=1.6, alpha=0.8, zorder=15))
cxy = np.array([fxy(np.array([a, b, f(a, b)])) for a, b in curve])
fig.add_artist(plt.Line2D(cxy[:, 0], cxy[:, 1], transform=fig.transFigure, color=INK, lw=2.4, zorder=16))
label(np.array([*curve[0], f(*curve[0])]), r'$\psi(t)$', dx=-0.01, color=INK, ha='right', va='center', fontsize=24)
arrow(P, P + v, color=RED, lw=2.6)
arrow(P, P + vt, color=BLUE, lw=3.0)
(x0, y0), (x1, y1), (xp, yp) = fxy(P + v), fxy(P + vt), fxy(P)
fig.add_artist(plt.Line2D([x0, x1], [y0, y1], transform=fig.transFigure, color=GREY, lw=1.6, ls=(0, (3, 3)), zorder=19))
fig.add_artist(plt.Line2D([xp], [yp], transform=fig.transFigure, marker='o', ms=10, color=INK, zorder=25))

label(P + v, r'$-i\hat H_{\mathrm{eff}}|\psi\rangle$', color=RED, ha='left', va='bottom', fontsize=26)
label(P + vt, r'$|\dot\psi\rangle = \mathbb{P}_\psi\,(-i\hat H_{\mathrm{eff}}|\psi\rangle)$', dy=-0.06, color=BLUE, ha='left', va='top', fontsize=24)
label(P, r'$|\psi\rangle$', dx=-0.01, dy=-0.02, color=INK, ha='right', va='top', fontsize=26)
label(corners[0], r'$T_\psi\mathcal{M}$', dy=-0.01, color='#a86f12', ha='right', va='top', fontsize=24)
label(np.array([-1.6, -1.6, f(-1.6, -1.6)]), r'$\mathcal{M}$', dx=-0.015, color=BLUE, ha='right', va='center', fontsize=30)   # outside the sheet, at its left tip

OUT.mkdir(exist_ok=True)
fig.savefig(OUT / 'fig_manifold.png', dpi=300, transparent=True, bbox_inches='tight', pad_inches=0.05)
print('wrote fig_manifold.png')

# trim the empty margins left by the 3D axes box
from PIL import Image
im = Image.open(OUT / 'fig_manifold.png')
x0, y0, x1, y1 = im.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()
pad = 30
im.crop((max(x0 - pad, 0), max(y0 - pad, 0), min(x1 + pad, im.width), min(y1 + pad, im.height))).save(OUT / 'fig_manifold.png', dpi=(300, 300))
