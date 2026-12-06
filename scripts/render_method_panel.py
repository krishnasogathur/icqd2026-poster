"""Method panel: the existing manifold sketch and trajectory schematic, rearranged as one flow.
  Ansatz  ->  between jumps (TDVP, manifold sketch)  <->  at a jump      (row 1)
  average over M independent trajectories on the GPU                      (row 2)
No new illustrations; equations as in render_equations_tex.py (eq_tdvp_jumps).
Printed width 388 mm. Run from repo root: python3 scripts/render_method_panel.py
"""
import shutil
import subprocess
import tempfile
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'figures'
tmp = Path(tempfile.mkdtemp())
shutil.copy(OUT / 'fig_manifold.png', tmp / 'manifold.png')
shutil.copy(OUT / 'fig_methods_schematic.png', tmp / 'traj.png')

TEX = r"""\documentclass[border=1.5mm]{standalone}
\usepackage[T1]{fontenc}\usepackage{amsmath,amssymb,bm}\usepackage{lmodern}\usepackage{exscale}\usepackage[scaled=0.95]{helvet}\renewcommand{\familydefault}{\sfdefault}
\usepackage{xcolor,graphicx,array}
\definecolor{ink}{HTML}{1B2A3A}\definecolor{blu}{HTML}{3B7CC4}\definecolor{gry}{HTML}{4A5866}
\newcommand{\hd}[1]{{\color{blu}\bfseries\fontsize{21}{26}\selectfont #1}}
\newcommand{\note}[1]{{\color{gry}\fontsize{17}{22}\selectfont #1}}
\newcommand{\step}[1]{{\color{gry}\fontsize{30}{30}\selectfont$\boldsymbol{#1}$}}
\begin{document}\color{ink}\fontsize{21}{28}\selectfont
\begin{minipage}{388mm}
\begin{tabular}{@{}>{\centering\arraybackslash}m{104mm}@{}>{\centering\arraybackslash}m{11mm}@{}>{\centering\arraybackslash}m{150mm}@{}>{\centering\arraybackslash}m{11mm}@{}>{\centering\arraybackslash}m{112mm}@{}}
\hd{Ansatz: manifold $\mathcal M$} & & \hd{Between jumps: TDVP on $\mathcal M$} & & \hd{Quantum jumps}\\[3mm]
$\begin{aligned}|\psi\rangle&=\sum_{s}|s\rangle\otimes\sum_{i=1}^{N_G}c_{si}\,|\bm{\alpha}_{si}\rangle\\[2mm]
|\bm{\alpha}\rangle&=\bigotimes_k|\alpha_k\rangle,\quad \alpha_k=x_k+iy_k\end{aligned}$\par\vspace{2mm}
\note{$N_G$ coherent states per internal level $s$}\par\vspace{3mm}
$\bm{\alpha}_{ei}\leftarrow\bm{\alpha}_{gi}+i\bm{\eta}$\par\vspace{1mm}
\note{$|e\rangle$ seeded at the laser image of $|g\rangle$}
& \step{\rightarrow} &
\includegraphics[width=132mm]{manifold.png}\par\vspace{2mm}
$\begin{gathered}(g_{\mu\nu}+\epsilon\,\delta_{\mu\nu})\,\dot z^{\nu}=\mathrm{Im}\,\langle\partial_{\mu}\psi|H_{\mathrm{eff}}|\psi\rangle\\[1mm]
g_{\mu\nu}=\mathrm{Re}\,\langle\partial_{\mu}\psi|\partial_{\nu}\psi\rangle,\quad z=(\mathrm{Re}\,c,\,\mathrm{Im}\,c,\,\bm{x},\,\bm{y})\end{gathered}$\par\vspace{1mm}
\note{$\partial_\mu=\partial/\partial z^\mu$; \ $\epsilon$: Tikhonov regularization}
& \step{\rightleftarrows} &
\note{jump when $\lVert\tilde\psi(t)\rVert^2$ crosses $r\sim U(0,1)$}\par\vspace{1mm}
\note{$\tilde\psi$: unnormalized no-jump state}\par\vspace{2mm}
$\displaystyle|\psi\rangle\to\frac{L_j|\psi\rangle}{\lVert L_j|\psi\rangle\rVert}$\par\vspace{4mm}
$D(\beta)|\alpha\rangle=e^{i\,\mathrm{Im}(\beta\bar\alpha)}|\alpha+\beta\rangle$\par\vspace{3mm}
$\Rightarrow\ (c_{si},\bm{\alpha}_{si})\to(c^\prime_{s^\prime i},\,\bm{\alpha}_{si}+\bm{\beta}_j)$\par\vspace{2mm}
\note{stays in $\mathcal M$: the jump is exact}
\end{tabular}

\vspace{3mm}
\begin{tabular}{@{}m{236mm}@{}>{\raggedleft\arraybackslash}m{152mm}@{}}
\hd{Average over $M$ independent trajectories, in parallel on the GPU} &
$\displaystyle\langle O\rangle(t)\approx\frac{1}{M}\sum_{m=1}^{M}\frac{\langle\psi_m(t)|O|\psi_m(t)\rangle}{\langle\psi_m(t)|\psi_m(t)\rangle}$
\end{tabular}

\vspace{1mm}
\centering\includegraphics[width=318mm]{traj.png}
\end{minipage}
\end{document}
"""
(tmp / 'm.tex').write_text(TEX)
r = subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', 'm.tex'], cwd=tmp,
                   capture_output=True, text=True)
if r.returncode:
    raise RuntimeError(r.stdout[-2000:])
subprocess.run(['pdftocairo', '-r', '300', '-png', '-transp', '-singlefile', str(tmp / 'm.pdf'),
                str(OUT / 'fig_method_panel')], check=True)
print('wrote fig_method_panel')
