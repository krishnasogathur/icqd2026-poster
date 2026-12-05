"""Setup panel for the single-ion, three-mode case: sketch (trap axes, laser along (1,1,1), spontaneous emission
with the linear-z dipole pattern P(n) = 3/(8 pi) sin^2(theta)) next to the parameters.
Model: fixed laser wavevector, linear-z emission.
Printed width 388 mm. Run from repo root: python3 scripts/render_single_ion_setup.py
"""
import subprocess
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parents[1] / 'figures'
MM = 1 / 25.4
INK, ION, TRAP, LASER, EMIT, GREY = '#1b2a3a', '#3b7cc4', '#55789f', '#c0392b', '#6b4fa3', '#8a96a3'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 15, 'text.color': INK, 'mathtext.fontset': 'cm'})
tmp = Path(tempfile.mkdtemp())

fig = plt.figure(figsize=(250 * MM, 98 * MM))
a = fig.add_axes([0.12, -0.42, 0.76, 1.84], projection='3d')
a.set_axis_off(); a.view_init(elev=17, azim=-58); a.set_proj_type('ortho')
L = 1.45
a.set_xlim(-L, L); a.set_ylim(-L, L); a.set_zlim(-L * 0.72, L * 0.72); a.set_box_aspect((1, 1, 0.72))

# dipole pattern: r = sin^2(theta) revolved about z
th, ph = np.meshgrid(np.linspace(0, np.pi, 60), np.linspace(0, 2 * np.pi, 90))
r = 1.05 * np.sin(th) ** 2
a.plot_surface(r * np.sin(th) * np.cos(ph), r * np.sin(th) * np.sin(ph), r * np.cos(th), color=EMIT, alpha=0.2,
               linewidth=0, antialiased=True, shade=True, zorder=1)
t = np.linspace(0, 2 * np.pi, 200)
a.plot(1.05 * np.cos(t), 1.05 * np.sin(t), 0 * t, color=EMIT, lw=1.2, alpha=0.7)

# trap axes, each a mode
for vec, lab, off in (((1, 0, 0), r'$x:\ \nu_x=2\,\Gamma$', (0.2, 0, -0.14)), ((0, 1, 0), r'$y:\ \nu_y=1.85\,\Gamma$', (0, 0.12, 0.1)),
                      ((0, 0, 1), r'$z:\ \nu_z=1.7\,\Gamma$', (0, 0.1, 0.02))):
    v = np.array(vec) * (1.5 if vec[2] == 0 else 1.0)
    a.plot(*zip(-v, v), color=TRAP, lw=1.6)
    a.quiver(*(0.86 * v), *(0.14 * v), color=TRAP, lw=1.6, arrow_length_ratio=0.9)
    a.text(*(v + np.array(off)), lab, color=TRAP, fontsize=17, ha='left', va='center')

# laser along (1,1,1)
k = np.ones(3) / np.sqrt(3)
a.quiver(*(-1.75 * k), *(1.5 * k), color=LASER, lw=3.4, arrow_length_ratio=0.14)
fig.text(0.01, 0.5, 'laser\n' r'$\hat k_L=(1,1,1)/\sqrt{3}$' '\n' r'$\Delta=\Omega=2\,\Gamma$', color=LASER, fontsize=17,
         ha='left', va='center', linespacing=1.5)

# one emitted photon along n, wavy
n = np.array([np.cos(0.55), np.sin(0.55), 0.18]); n /= np.linalg.norm(n)
perp = np.cross(n, [0, 0, 1]); perp /= np.linalg.norm(perp); perp = np.cross(perp, n)
s = np.linspace(0.3, 1.45, 200)
w = 0.06 * np.sin(2 * np.pi * (s - 0.3) / 0.19)
pts = np.outer(s, n) + np.outer(w, perp)
a.plot(*pts.T, color=EMIT, lw=2.4)
a.quiver(*(1.45 * n), *(0.2 * n), color=EMIT, lw=2.4, arrow_length_ratio=0.8)
a.text(*(1.72 * n + np.array([0, 0.05, 0])), r'$\hat n$', color=EMIT, fontsize=19, ha='left', va='center')

a.scatter([0], [0], [0], s=420, color=ION, depthshade=False, zorder=10)
fig.text(0.99, 0.04, 'emission, dipole ' r'$\parallel z$' '\n' r'$\mathcal{P}(\hat n)=\frac{3}{8\pi}\,\sin^2\theta$', color=EMIT,
         fontsize=17, ha='right', va='bottom', linespacing=1.6)
fig.savefig(tmp / 's.pdf', transparent=True); plt.close(fig)

TEX = r"""\documentclass[border=1.5mm]{standalone}
\usepackage[T1]{fontenc}\usepackage{amsmath,amssymb,bm}\usepackage{lmodern}\usepackage{exscale}\usepackage[scaled=0.95]{helvet}\renewcommand{\familydefault}{\sfdefault}
\usepackage{xcolor,graphicx,array}
\definecolor{ink}{HTML}{1B2A3A}\definecolor{gry}{HTML}{4A5866}
\definecolor{las}{HTML}{C0392B}\definecolor{emi}{HTML}{6B4FA3}\definecolor{trp}{HTML}{55789F}
\newcommand{\lb}[2]{{\color{#1}\bfseries #2}}
\begin{document}\color{ink}\fontsize{22}{29}\selectfont
\begin{tabular}{@{}m{250mm}@{\hspace{6mm}}m{128mm}@{}}
\includegraphics[width=250mm]{s.pdf} &
$\displaystyle\eta_k=\eta\,\big(\hat k_L\!\cdot\hat e_k\big)\sqrt{\nu_x/\nu_k}$\par\vspace{2mm}
{\color{gry}\fontsize{18}{24}\selectfont $\eta=k_L\sqrt{\hbar/2m\nu_x}$}\par\vspace{9mm}
{\bfseries 1D simulations:} only $x$ mode
\end{tabular}
\end{document}
"""
(tmp / 'm.tex').write_text(TEX)
r_ = subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', 'm.tex'], cwd=tmp,
                    capture_output=True, text=True)
if r_.returncode:
    raise RuntimeError(r_.stdout[-2000:])
subprocess.run(['pdftocairo', '-r', '300', '-png', '-transp', '-singlefile', str(tmp / 'm.pdf'),
                str(OUT / 'fig_single_setup')], check=True)
print('wrote fig_single_setup')
