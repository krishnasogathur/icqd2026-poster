# ICQD 2026 poster: multimode laser cooling of trapped ions

**Efficient simulation of multimode laser cooling dynamics in trapped-ion systems**
Krishna Balaji Sogathur, Athreya Shankar. International Conference on Quantum Dynamics (ICQD), IIT Bombay, 7–10 December 2026.

- [Open the poster PDF](https://raw.githubusercontent.com/krishnasogathur/icqd2026-poster/main/icqd2026_poster.pdf).
- `figures/`: every figure, equation strip and caption image on the poster (PNG, 300 dpi at printed size, transparent background).
- `scripts/`: the plotting script for each image.
- `data/`: the curves the scripts read. These are ensemble means and variances from the trajectory simulations, not the raw trajectories.

## Figures

| Poster section | Image in `figures/` | Script in `scripts/` | Data in `data/` |
|---|---|---|---|
| Model | `fig_model_panel` | `render_model_panel.py` | none (schematic) |
| Method | `fig_method_panel` | `render_method_panel.py` | none; uses `fig_manifold` and `fig_methods_schematic` |
| Method (parts) | `fig_manifold` | `render_manifold.py` | none (schematic) |
| Method (parts) | `fig_methods_schematic` | `render_trajectory_sketch.py` | none (illustrative, not simulation output) |
| One ion, one mode | `eq_case_1mode` | `render_equations_tex.py` | none |
| One ion, one mode | `fig_onemode_matched` | `render_onemode_matched.py` | `ada_matched_20261205/one_curves.csv` |
| One ion, one mode | `fig_singlemode_long` | `render_singlemode_long.py` | `dipole_nbar10/poster_singlemode/recoil_on_T200/comparison.csv` |
| One ion, three modes | `fig_single_setup` (sketch and runtime versus N_G) | `render_single_ion_setup.py` | `ada_runtime_20261206/three_mode_runtime.csv` |
| One ion, three modes | `fig_single_1d3d` | `render_single_ion.py` | `dipole_nbar10/ng6_ng8_analysis/poster_eta_scan.csv` |
| One ion, three modes | `fig_single_3dconv` | `render_single_ion.py` | `dipole_nbar10/nokick_T200_more/matched_2048_NG8/curves.npz`, `dipole_nbar10/nokick_T200_more/third_moment/points.csv` |
| Four ions | `eq_case_4ion` | `render_equations_tex.py` | none |
| Four ions | `fig_trap_ratio_schematic` | `render_trap_ratio.py` | `four_ion_regimes_20261119/trap_hamiltonian.py` (mode frequencies) |
| Four ions | `fig_panel3_spacing`, `fig_panel3_crossings` | `render_fourion_spacing.py` | `four_ion_regimes_20261119/equal2_T20/*.npz`, `four_ion_regimes_20261119/equal2_NG6_T20/curves_progress.npz` |
| Four ions | `fig_fourion_matched` | `render_fourion_matched.py` | `ada_matched_20261205/four_curves.csv` |
| Captions | `cap_1d3d`, `cap_3dconv`, `cap_4ion`, `cap_4conv` | `render_equations_tex.py` | none |

## Regenerating the figures

Run each script from the repository root, for example:

```
python3 scripts/render_fourion_matched.py
```

`render_method_panel.py` needs `fig_manifold.png` and `fig_methods_schematic.png` to exist, so run `render_manifold.py` and `render_trajectory_sketch.py` before it.

Requirements: Python 3 with `numpy`, `pandas`, `matplotlib` and `pillow`; `pdflatex` (with `standalone`, `lmodern`, `helvet`, `bm`) and `pdftocairo` for the equation strips and the three composite panels.
