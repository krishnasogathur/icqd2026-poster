"""Typeset the poster's equation blocks with real LaTeX (pdflatex + standalone, Latin Modern),
then rasterise at 300 dpi. Printed width = 388 mm (one A0 column), so \\fontsize is printed pt.

Equations follow the implemented models:
  four ions  - data/four_ion_regimes_20261119/trap_hamiltonian.py
Run from repo root: python3 scripts/render_equations_tex.py
"""
import re
import subprocess
import tempfile
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'figures'

PRE = r"""\documentclass[border=1.5mm]{standalone}
\usepackage[T1]{fontenc}\usepackage{amsmath,amssymb,bm}\usepackage{lmodern}\usepackage{exscale}\usepackage[scaled=0.95]{helvet}\renewcommand{\familydefault}{\sfdefault}
\usepackage{xcolor}\definecolor{ink}{HTML}{1B2A3A}\definecolor{blu}{HTML}{3B7CC4}\definecolor{gry}{HTML}{4A5866}
\usepackage{array}
\begin{document}\color{ink}
\begin{minipage}{384mm}
"""
POST = r"""
\end{minipage}
\end{document}
"""


def render(name, body):
    if not body.lstrip().startswith(r'\centering'):
        body = r'\raggedright ' + re.sub(r'(?<!\\mbox\{)\$([^$]+)\$', r'\\mbox{$\1$}', body)
    with tempfile.TemporaryDirectory() as d:
        tex = Path(d) / 'e.tex'
        tex.write_text(PRE + body + POST)
        r = subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', 'e.tex'],
                           cwd=d, capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(r.stdout[-1500:])
        subprocess.run(['pdftocairo', '-r', '300', '-png', '-transp', '-singlefile', str(Path(d) / 'e.pdf'),
                        str(OUT / name)], check=True)
    print('wrote', name)


def labelled(rows, size, label_w='48mm', skip='6pt'):
    lines = [r'\centering\fontsize{%d}{%d}\selectfont' % (size, int(size * 1.3)),
             r'\renewcommand{\arraystretch}{1.55}',
             r'\begin{tabular}{@{}>{\raggedright\arraybackslash}m{%s}@{}m{300mm}@{}}' % label_w]
    for lab, eq in rows:
        lines.append(r'{\color{gry}\fontsize{%d}{%d}\selectfont %s} & %s \\[%s]'
                     % (size - 4, size, lab, eq, skip))
    lines.append(r'\end{tabular}')
    return '\n'.join(lines)


render('eq_case_1mode', r'\fontsize{24}{31}\selectfont '
       r'$\displaystyle H=\nu_x\,a^\dagger a+\frac{\Delta}{2}\,\sigma^z+\frac{\Omega}{2}\big(\sigma^+D(i\eta_x)+\mathrm{h.c.}\big)$, '
       r'\quad $L=\sqrt{\Gamma}\,\sigma^-$\\[5pt]'
       r'One ion, one mode $k=x$: \ $\nu_x=2\Gamma$, \ $\eta_x=\eta/\sqrt{3}$, \ $\Delta=\Omega=2\Gamma$, \ $\bar n=10$, \ $M=1024$ trajectories.')

# Four-ion model: general trap + Coulomb Hamiltonian -> transverse normal modes -> laser model.
# Transverse Hessian (units of l = (e^2/4 pi eps0 m w_z^2)^(1/3)): A_ii = sum_k |u_i-u_k|^-3, A_ij = -|u_i-u_j|^-3,
# eigenvalues lambda_k, eigenvectors b_jk; nu_k = w_x sqrt(1 - lambda_k/r^2) as in trap_hamiltonian.py.
# Parameter values live in the figure captions, not here.
render('eq_case_4ion', r'\fontsize{23}{31}\selectfont '
       r'Four ions in a chain along $z$; one laser along $x$, tuned to the transverse center-of-mass mode ($\Delta=\omega_x$).\\[2pt]'
       r'All four collective transverse modes are simulated, each starting at $\bar n=2$.\\[2pt]'
       r'$\nu_k=\omega_x\sqrt{1-\lambda_k/r^2}$, $r=\omega_x/\omega_z$ '
       r'{\color{gry}($\lambda_k$: Coulomb eigenvalues [5]).}')


# Figure captions, typeset like the equations (printed 22 pt, grey) so symbols match the figures.
CAPS = {
    'cap_1d3d': r'1D simulations: only the $x$ mode. \ $\bar n=10$, \ $N_G=8$, \ $M=1024$, with emission recoil.\\[2pt]'
                r'$\eta_k=\eta\,\big(\hat k_L\!\cdot\hat e_k\big)\sqrt{\nu_x/\nu_k}$, \ $\eta=k_L\sqrt{\hbar/2m\nu_x}$.',
    'cap_3dconv': r'$\eta=0.5$, $M=2048$ per $N_G$. Deviation from $N_G=8$ in $\langle n_x\rangle$ and '
                  r'$\mathrm{Var}(n_x)$; right: $|\Delta\langle n_x^3\rangle|$ at $\Gamma t=200$ (log).',
    'cap_4ion': r'Left: $\langle n_{\mathrm{COM}}\rangle$ vs $r=\omega_x/\omega_z$ ($N_G=4$; $\circ$ $N_G=6$) and the COM-only '
                r'master equation. Right: $\Gamma t$ at which $\langle n_{\mathrm{COM}}\rangle=0.1$. \ $N=4$, '
                r'$\omega_x=\Delta=40\,\Gamma$, $\Omega=28.5\,\Gamma$, $\eta=0.5$, $\bar n=2$, $M=1024$.',
    'cap_4conv': r'$r=2.1$, $M=1024$ trajectories per $N_G$.',
}
for _name, _body in CAPS.items():
    render(_name, r'\fontsize{22}{29}\selectfont\color{gry} ' + _body)
