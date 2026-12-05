# Magnetic systems

Spin-polarised CP2K SCF runs (UKS, Broyden mixing, Fermi–Dirac smearing) of 350 calculations: dimers, bulk crystals, Heusler compounds, oxides and metal slabs with water. Every calculation is listed in [`results.csv`](results.csv), including those that did not converge and those without a reference yet.

Sets (column `set`):
- `gpw` (169): GPW, GTH pseudopotentials.
- `gapw_gth` (65): GAPW with GTH pseudopotentials, `GMIX_P T`.
- `ae` (45), `ae_metal` (27), `ae_ligand` (29): GAPW with all-electron pob-TZVP-rev2 basis sets on all atoms, on the metal atoms only, or on the ligand atoms only.
- `slab` (15): Cr(001), Fe(001), Co(0001), Ni(111) and NiO(001) slabs with water, each in three stages (1000 K, 10 K and 300 K electronic temperature); each stage restarts from the wavefunction of the stage before.

CP2K versions (printed in every `run.out`):
- `gpw`, `gapw_gth`, `ae*`: CP2K master 0fa5e2d5b4 with PR [cp2k/cp2k#6754](https://github.com/cp2k/cp2k/pull/6754) (spin and charge density mixed in one Broyden history).
- `slab`: CP2K 0b96c0df73 with PR #6754 and a local `SPIN_SEARCH` and Broyden history reset that are not in CP2K.

Ten calculations did not converge. One of them (`heusler/Pd2MnSn_FM_Pd0.1`) stops at the start because of an input error. The other nine were rerun in five variants with up to 1000 SCF steps (`fallback_runs/`): more steps (`v1_more_steps`), `ALPHA_MAG = ALPHA` (`v2_alpha_mag`), `BETA_MAG 0.5` (`v2_beta_mag`), `ALPHA 0.1` (`v3_alpha01`), and CP2K master 0fa5e2d5b4 without PR #6754 (`v4_master`). The 300 K slab stages of Fe(001) and Ni(111) start from the 10 K fallback run named in `fallback_run_converged` of their 10 K stage.

Columns of `results.csv`:
- `reference_energy_Ha`: the lowest converged CP2K energy of the same system over all runs, not a result of another code. `no reference yet` for the slabs, which have no independent reference energy.
- `magnetisation_safe`: `yes` if the final energy is within 1 meV of the reference energy and at least two runs with different builds or settings reach it; `no` with the energy above the reference; `no reference yet` if only this run reaches the lowest energy, and for all slabs.
- `folder`: the CP2K input `run.inp` and output `run.out` of the run.

Wavefunction restart files are not included; they are written by the run of the stage before.
