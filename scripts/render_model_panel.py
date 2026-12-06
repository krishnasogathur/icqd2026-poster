"""Model panel for the poster: three steps read left to right, each a sub-heading, a sketch and its equation.
  1  each ion a local trap oscillator, coupled to its neighbours by Coulomb repulsion
  2  -> collective modes nu_k (mode vectors of the four-ion chain, data/.../trap_hamiltonian.py conventions)
  3  laser couples each spin to all modes; spontaneous emission
Colours tie each sketch element to its term in the equation. Printed width 388 mm (one A0 column).
Run from repo root: python3 scripts/render_model_panel.py  ->  figures/fig_model_panel.png
"""
import subprocess
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch

OUT = Path(__file__).resolve().parents[1] / 'figures'
MM = 1 / 25.4
INK, ION, TRAP, COUL, LASER, EMIT, GREY = '#1b2a3a', '#3b7cc4', '#7a9cc0', '#2e8b57', '#c0392b', '#6b4fa3', '#8a96a3'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 15, 'text.color': INK,
                     'mathtext.fontset': 'cm'})
U = np.array([-1.4368, -0.4544, 0.4544, 1.4368])           # four-ion equilibrium positions (units of l)
W = (122, 82, 170)                                          # printed widths of the three sketches, mm
H = 52                                                      # printed height, mm


def spring(a, p, q, n=5, amp=0.11, **kw):
    p, q = np.asarray(p, float), np.asarray(q, float)
    d = q - p; L = np.hypot(*d); t = d / L; nrm = np.array([-t[1], t[0]])
    s = np.linspace(0, 1, 4 * n + 1)
    off = amp * np.sin(2 * np.pi * n * s)
    lead = 0.14
    s2 = lead + (1 - 2 * lead) * s
    pts = p[None] + np.outer(s2 * L, t) + np.outer(off, nrm)
    pts = np.vstack([p, pts, q])
    a.plot(pts[:, 0], pts[:, 1], **kw)


def wavy(a, p, q, n=4, amp=0.07, color=EMIT, lw=2.2, head=16):
    p, q = np.asarray(p, float), np.asarray(q, float)
    d = q - p; L = np.hypot(*d); t = d / L; nrm = np.array([-t[1], t[0]])
    s = np.linspace(0, 0.86, 200)
    pts = p[None] + np.outer(s * L, t) + np.outer(amp * np.sin(2 * np.pi * n * s / 0.86), nrm)
    a.plot(pts[:, 0], pts[:, 1], color=color, lw=lw, solid_capstyle='round')
    a.add_patch(FancyArrowPatch(pts[-1], q, arrowstyle='-|>', mutation_scale=head, color=color, lw=lw,
                                shrinkA=0, shrinkB=0))


def canvas(w, xlim, ylim):
    fig = plt.figure(figsize=(w * MM, H * MM))
    a = fig.add_axes([0, 0, 1, 1]); a.set_xlim(*xlim); a.set_ylim(*ylim); a.axis('off')
    return fig, a


tmp = Path(tempfile.mkdtemp())

# ---- 1. each ion is a local oscillator (transverse, omega_x); Coulomb springs couple neighbours
yl = (-0.78, 0.86); xl = tuple(np.array([-0.5, 0.5]) * (yl[1] - yl[0]) * W[0] / H)
fig, a = canvas(W[0], xl, yl)
X = U * 0.84 + 0.30
yi, yb, kw_, hw, R = 0.3, -0.6, 5.6, 0.3, 0.19
for i in range(3):
    spring(a, (X[i] + R, yi), (X[i + 1] - R, yi), n=4, amp=0.085, color=COUL, lw=2.4,
           zorder=2, solid_joinstyle='round')
dx = np.linspace(-hw, hw, 80)
for x, up in zip(X, (1, -1, 1, 1)):
    a.plot(x + dx, yb + kw_ * dx ** 2, color=TRAP, lw=2.6, zorder=1, solid_capstyle='round')
    for lev in (0.1, 0.27, 0.44):
        h = np.sqrt(lev / kw_)
        a.plot([x - h, x + h], [yb + lev] * 2, color=INK, lw=1.5, zorder=1)
    # each ion as a Bloch sphere: outline, meridians, dashed equator, internal-level arrow from the centre
    a.add_patch(Circle((x, yi), R, facecolor='white', edgecolor=INK, lw=2.2, zorder=3))
    for wdt in (0.45, 1.1):
        a.add_patch(Ellipse((x, yi), wdt * R, 2 * R, facecolor='none', edgecolor='#c3cad6', lw=1.1, zorder=4))
    a.add_patch(Ellipse((x, yi), 2 * R, 0.55 * R, facecolor='none', edgecolor=GREY, lw=1.3, ls=(0, (3, 2)), zorder=4))
    a.add_patch(FancyArrowPatch((x, yi), (x, yi + 0.97 * R * up), arrowstyle='-|>', mutation_scale=13,
                                color=ION, lw=2.3, shrinkA=0, shrinkB=0, zorder=6))
    a.add_patch(Circle((x, yi), 0.022, color=INK, zorder=7))
a.text(X[0], yi + 0.36, 'internal level', color=ION, ha='center', va='bottom', fontsize=12.5)
a.text(0.5 * (X[1] + X[3]), yi + 0.36, 'Coulomb repulsion', color=COUL, ha='center', va='bottom', fontsize=15)
a.annotate('', xy=(X[0] - 0.36, yb + 0.1), xytext=(X[0] - 0.36, yb + 0.27),
           arrowprops=dict(arrowstyle='<->', color='#55789f', lw=1.4, shrinkA=0, shrinkB=0))
a.text(X[0] - 0.42, yb + 0.185, r'$\omega_x$', color='#55789f', ha='right', va='center', fontsize=19)
# chain axis z (axial), laser and cooled motion along x (transverse)
ox, oy = xl[0] + 0.2, yi - 0.2
for tip in ((ox + 0.42, oy), (ox, oy + 0.6)):
    a.add_patch(FancyArrowPatch((ox, oy), tip, arrowstyle='-|>', mutation_scale=12, color=GREY, lw=1.6,
                                shrinkA=0, shrinkB=0, zorder=2))
a.text(ox + 0.21, oy - 0.04, 'z: axial', color=GREY, ha='center', va='top', fontsize=11.5)
a.text(ox - 0.05, oy + 0.3, 'x: transverse', color=GREY, ha='right', va='center', rotation=90, fontsize=11.5)
fig.savefig(tmp / 'p1.pdf', transparent=True); plt.close(fig)

# ---- 2. collective modes: transverse mode vectors of the four-ion chain
A = np.zeros((4, 4))
for i in range(4):
    for j in range(4):
        if i != j:
            A[i, j] = -abs(U[i] - U[j]) ** -3
    A[i, i] = -A[i].sum()
lam, B = np.linalg.eigh(A)                                  # lam[0] = 0 is the centre-of-mass mode
yl = (-0.75, 3.45); xl = tuple(np.array([-0.5, 0.5]) * (yl[1] - yl[0]) * W[1] / H)
fig, a = canvas(W[1], xl, yl)
sx = 0.66
for row, m in enumerate((0, 1, 3)):
    y0 = 2.55 - 1.25 * row
    b = B[:, m] * np.sign(B[0, m]) if m else np.abs(B[:, m])
    a.plot([U[0] * sx - 0.3, U[-1] * sx + 0.3], [y0, y0], color='0.8', lw=1.2, zorder=0)
    for x, v in zip(U * sx, b):
        a.add_patch(FancyArrowPatch((x, y0 + 0.15 * np.sign(v)), (x, y0 + np.sign(v) * (0.15 + 0.12 + 0.42 * abs(v) / np.abs(b).max())), arrowstyle='-|>', mutation_scale=15,
                                    color=COUL, lw=2.4, shrinkA=0, shrinkB=0, zorder=4))
        a.add_patch(Circle((x, y0), 0.15, color=ION, zorder=3))
    a.text(U[0] * sx - 0.5, y0, (r'$\nu_1$', r'$\nu_2$', r'$\nu_N$')[row], ha='right', va='center', fontsize=20)
a.text(U[-1] * sx + 0.42, 2.55, 'COM', ha='left', va='center', fontsize=14, color=GREY)
a.text(-1.9, 0.68, r'$\vdots$', ha='center', va='center', fontsize=20, color=GREY)
fig.savefig(tmp / 'p2.pdf', transparent=True); plt.close(fig)

# ---- 3. laser + emission on one ion: |g,n> -> |e,n-1> -> |g,n-1>
fig, a = canvas(W[2], (-10, 160), (0, H))
nu, g0, e0, x0, w = 6.2, 7.0, 32.0, 52, 34
for kk, lab in enumerate((r'$n-1$', r'$n$', r'$n+1$')):
    for base in (g0, e0):
        a.plot([x0, x0 + w], [base + kk * nu] * 2, color=INK, lw=2.2)
        a.text(x0 + w + 2, base + kk * nu, lab, ha='left', va='center', fontsize=16)
a.text(x0 - 3, g0 + nu, r'$|g\rangle$', ha='right', va='center', fontsize=21)
a.text(x0 - 3, e0 + nu, r'$|e\rangle$', ha='right', va='center', fontsize=21)
a.add_patch(FancyArrowPatch((x0 + 8, g0 + nu), (x0 + 13, e0), arrowstyle='-|>', mutation_scale=22, lw=3,
                            color=LASER, shrinkA=0, shrinkB=0))
a.text(x0 - 14, 26, 'laser\n' r'$\Omega,\ \Delta$', color=LASER, fontsize=16, ha='right', va='center',
       linespacing=1.3)
wavy(a, (x0 + 24, e0), (x0 + 24, g0), n=6, amp=1.1, head=18)
a.text(x0 + w + 20, 30, 'emission\n' r'$\Gamma$', color=EMIT, fontsize=16, ha='left', va='center',
       linespacing=1.3)
a.annotate('', xy=(x0 + w + 19, g0 + nu), xytext=(x0 + w + 19, g0 + 2 * nu),
           arrowprops=dict(arrowstyle='<->', color=GREY, lw=1.4))
a.text(x0 + w + 20.5, g0 + 1.5 * nu, r'$\nu_k$', va='center', color=GREY, fontsize=16)
fig.savefig(tmp / 'p3.pdf', transparent=True); plt.close(fig)

# ---- compose with LaTeX
TEX = r"""\documentclass[border=1.5mm]{standalone}
\usepackage[T1]{fontenc}\usepackage{amsmath,amssymb,bm}\usepackage{lmodern}\usepackage{exscale}\usepackage[scaled=0.95]{helvet}\renewcommand{\familydefault}{\sfdefault}
\usepackage{xcolor,graphicx,array}
\definecolor{ink}{HTML}{1B2A3A}\definecolor{blu}{HTML}{3B7CC4}\definecolor{gry}{HTML}{4A5866}
\definecolor{coul}{HTML}{2E8B57}\definecolor{las}{HTML}{C0392B}\definecolor{emi}{HTML}{6B4FA3}\definecolor{trp}{HTML}{55789F}
\newcommand{\hd}[1]{{\color{blu}\bfseries\fontsize{21}{26}\selectfont #1}}
\newcommand{\step}{\raisebox{28mm}{\color{gry}\fontsize{30}{30}\selectfont$\boldsymbol{\rightarrow}$}}
\begin{document}\color{ink}\fontsize{21}{28}\selectfont
\begin{tabular}{@{}>{\centering\arraybackslash}p{122mm}@{}>{\centering\arraybackslash}p{9mm}@{}>{\centering\arraybackslash}p{82mm}@{}>{\centering\arraybackslash}p{9mm}@{}>{\centering\arraybackslash}p{170mm}@{}}
\hd{Ions in a trap} & & \hd{Collective modes} & & \hd{Laser and emission, ion $j$}\\[2mm]
\includegraphics[width=122mm]{p1.pdf} & \step & \includegraphics[width=82mm]{p2.pdf} & \step & \includegraphics[width=170mm]{p3.pdf}\\[3mm]
\parbox[t]{122mm}{\centering$\begin{aligned}[t]H_{\mathrm{ions}}={}&\sum_j\Big[\frac{\mathbf p_j^{2}}{2m}+{\color{trp}\frac{m}{2}\!\!\sum_{\alpha=x,y,z}\!\!\omega_\alpha^2\,r_{j\alpha}^2}\Big]\\[1mm]
&+{\color{coul}\sum_{i<j}\frac{e^2}{4\pi\varepsilon_0\,|\mathbf r_i-\mathbf r_j|}}\end{aligned}$}
&&
\parbox[t]{82mm}{\centering$\displaystyle H_{\mathrm{ions}}\simeq\sum_{k}\nu_k\,a_k^\dagger a_k$\\[4mm]
{\color{gry}\fontsize{17}{21}\selectfont each mode $k$ moves every ion\\[1mm] $\eta_{jk}$: Lamb--Dicke parameter\\ of ion $j$, mode $k$}}
&&
\parbox[t]{170mm}{\centering$\begin{aligned}[t]H_{\mathrm{laser}}&=\sum_j\Big[{\color{las}\frac{\Delta}{2}}\,\sigma_j^z+{\color{las}\frac{\Omega}{2}}\Big(\sigma_j^+\prod_k D_k(i\eta_{jk})+\mathrm{h.c.}\Big)\Big]\\[2mm]
L_j(\hat n)&=\sqrt{{\color{emi}\Gamma}\,\mathcal P(\hat n)}\;\sigma_j^-\prod_k D_k\big(-i\eta_{jk}(\hat n)\big)\\[2mm]H_{\mathrm{eff}}&=H_{\mathrm{ions}}+H_{\mathrm{laser}}-\frac{i{\color{emi}\Gamma}}{2}\sum_j\sigma_j^+\sigma_j^-\end{aligned}$}
\end{tabular}
\end{document}
"""
(tmp / 'm.tex').write_text(TEX)
r = subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', 'm.tex'], cwd=tmp,
                   capture_output=True, text=True)
if r.returncode:
    raise RuntimeError(r.stdout[-2000:])
subprocess.run(['pdftocairo', '-r', '300', '-png', '-transp', '-singlefile', str(tmp / 'm.pdf'),
                str(OUT / 'fig_model_panel')], check=True)
print('wrote fig_model_panel')
