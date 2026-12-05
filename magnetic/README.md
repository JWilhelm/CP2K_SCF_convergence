# Magnetic systems

Spin-polarised CP2K SCF runs (UKS, Broyden mixing, Fermi–Dirac smearing) of 350 calculations: dimers, bulk crystals, Heusler compounds, oxides and metal slabs with water. Every calculation is listed in [`results.csv`](results.csv), including those that did not converge and those without a reference yet.

Sets (column `set`):
- `gpw` (169): GPW, GTH pseudopotentials.
- `gapw_gth` (65): GAPW with GTH pseudopotentials, `GMIX_P T`.
- `ae` (45), `ae_metal` (27), `ae_ligand` (29): GAPW with all-electron pob-TZVP-rev2 basis sets on all atoms, on the metal atoms only, or on the ligand atoms only.
- `slab` (15): Cr(001), Fe(001), Co(0001), Ni(111) and NiO(001) slabs with water, each in three stages (1000 K, 10 K and 300 K electronic temperature); each stage restarts from the wavefunction of the stage before.

CP2K versions (printed in every `run.out`):
- `gpw`, `gapw_gth`, `ae*`: CP2K master 0fa5e2d5b4 with PR [cp2k/cp2k#6754](https://github.com/cp2k/cp2k/pull/6754) (spin and charge density mixed in one Broyden history).
- `slab`: CP2K master 4f3113c578 with two local commits (b685f19fce `SPIN_SEARCH`, 0b96c0df73 Broyden history reset) that are not in CP2K.

Ten calculations did not converge. One of them (`heusler/Pd2MnSn_FM_Pd0.1`) stops at the start: CP2K cannot put a start moment on the closed-shell Pd atom. The other nine were rerun in five variants with up to 1000 SCF steps (`fallback_runs/`): more steps (`v1_more_steps`), `ALPHA_MAG = ALPHA` (`v2_alpha_mag`), `BETA_MAG 0.5` (`v2_beta_mag`), `ALPHA 0.1` (`v3_alpha01`), and CP2K master 0fa5e2d5b4 without PR #6754 (`v4_master`). The 300 K slab stages of Fe(001) and Ni(111) start from the 10 K fallback run named in `fallback_run_converged` of their 10 K stage.

Columns of `results.csv`:
- `reference_energy_Ha`: the lowest converged CP2K energy of the same system over all runs, not a result of another code. `no reference yet` for the slabs, which have no independent reference energy.
- `magnetisation_safe`: `yes` if the final energy is within 1 meV of the reference energy and at least two runs with different builds or settings reach it; `no` with the energy above the reference; `no reference yet` if only this run reaches the lowest energy, and for all slabs.
- `folder`: the CP2K input `run.inp` and output `run.out` of the run.

Wavefunction restart files are not included; they are written by the run of the stage before.

## Three-stage runs of further test sets ([`recipe/`](recipe))

One table per test set; every system of a set is a row, also when a stage did not converge or did not run. Each run has three stages, each restarted from the wavefunction of the stage before: `s1000` (Fermi–Dirac 1000 K, Broyden, `SPIN_SEARCH` in the sets marked `search`), `st1` (10 K) and `st2` (300 K); `closed_shell_49` and `community_22` also have `plain` rows (one SCF from the atomic guess with the `st2` input). All runs use CP2K master 4f3113c578 with the two local commits named above. The column `folder` points to `runs/`; `stages` lists the stage folders, each with `run.inp` and `run.out`. Systems where the final stage was not reached are listed with the reason in [`failed_list.txt`](recipe/failed_list.txt).

| table | systems | final stage converged | magnetisation safe |
|---|---|---|---|
| `closed_shell_49` (the closed-shell systems of this repository) | 49 | 41 | 41 |
| `community_22` (crystals and slabs reported by CP2K users) | 22 | 16 | 16 |
| `magnetic_97` (53 solids, 40 Heusler compounds, 4 Fe cases) | 97 | 97 | 88 |
| `block1_0305` (large set without +U, at most 20 atoms) | 114 | 110 | 62 |
| `block2_0309` (large set without +U, more than 20 atoms) | 6 | 5 | 5 |
| `block6_published_0311` (Woods et al. 2019: 47, Herbst and Levitt 2022: 13) | 60 | 40 | 36 |
| `water_slabs_0313_search` / `_nosearch` (Fe(001), Cr(001), NiO(001) with water) | 3 / 3 | 2 / 2 | 2 / 2 |
| `water_slabs_0318_rightstart` (Co(0001), Ni(111) with water) | 2 | 1 | 1 |
| `wrongstart_97_search` / `_nosearch` (the 97 from a wrong magnetic start) | 97 / 97 | 97 / 96 | 88 / 87 |
| `wrongstart_210_search` / `_nosearch` (210 further systems from a wrong start; 19 not run yet) | 210 / 210 | 156 / 159 | 156 / 154 |

Reference energy: for the 97 (and their wrong-start runs) the lowest of 9–10 converged CP2K runs with different settings, and the magnetisation counts as safe when Quantum ESPRESSO 7.3.1 with the same GTH pseudopotentials finds the same state; for the other sets the lowest converged CP2K run of the system, safe when at least two runs from different starts reach it, otherwise `no reference yet`. A run whose final stage did not converge is never counted as safe.
