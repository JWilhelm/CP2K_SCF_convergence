# CP2K optimization of SCF settings

This repository tests which CP2K SCF setting converges every system of a broad test set in **one single run from `SCF_GUESS ATOMIC`**: no restarts, no two-step runs, and no tuning for single systems. The test set contains molecules, liquids, crystals, surfaces, interfaces and metals with up to 192 atoms. Every system is computed in every basis set from DZVP up to aug-TZ2 and ccGRB-Q, plus cc-pVQZ for all systems with elements H–Ar.

Basis-set labels used in this README: DZVP, TZVP and TZV2P are `DZVP-`, `TZVP-` and `TZV2P-MOLOPT-PBE-GTH`; aug-DZ2 and aug-TZ2 are the augmented sets `aug-DZVP-MOLOPT-GTH` tier 2 and `aug-TZVP-MOLOPT-GTH` tier 2; cc-pVQZ is `cc-pVQZ-GTH`.

Folders:
- [`closed_shell/`](closed_shell): the closed-shell (non-magnetic) systems, 49 systems and 25 displaced structures.
- [`molecules/`](molecules): 1447 spin-polarised calculations of 506 molecules (section "Molecule set" below).
- Magnetic solids will follow in a separate folder.

## Recommended setting

Diagonalisation with Broyden mixing (α 0.15, β 0.4 bohr⁻¹, 8 stored densities), Fermi–Dirac smearing at 300 K, an overlap matrix filtered with `CHOLESKY OFF` and `EPS_EIGVAL 1.0E-6`, and `EPS_SCF 1.0E-8`:

```
&SCF
  SCF_GUESS ATOMIC
  EPS_SCF 1.0E-8
  MAX_SCF 300
  ADDED_MOS <about 0.2 x number of occupied orbitals + 10>
  CHOLESKY OFF          ! orthogonalisation with S^-1/2 ...
  EPS_EIGVAL 1.0E-6     ! eigenvalues of S-matrix below 1e-6 removed
  &DIAGONALIZATION ON
    ALGORITHM STANDARD
  &END DIAGONALIZATION
  &MIXING ON
    METHOD BROYDEN_MIXING
    ALPHA 0.15
    BETA 0.4
    NBUFFER 8
  &END MIXING
  &SMEAR ON
    METHOD FERMI_DIRAC
    ELECTRONIC_TEMPERATURE [K] 300
  &END SMEAR
&END SCF
```

Use the same setting for insulators and metals, and for small and large basis sets. It is one run; no two-step run is recommended.

**Result:**
- This setting converges **490 of 490 runs** at `EPS_SCF 1.0E-8`: 322 of 322 runs with a band gap and 168 of 168 without.
- The final energies differ from the reference energies without filtering (definition below) by at most 3.3 meV/atom, except Pd(111) with aug-DZ2 (known problem below).
- Number of SCF steps at `EPS_SCF 1.0E-8`:

  | Runs | Median | Maximum |
  |---|---|---|
  | With a band gap (322) | 28 | 163 |
  | Without a band gap (168) | 33.5 | 177 |

- The runs with the most steps are Pt(111)/water: 177 (TZVP), 174 (aug-DZ2), 165 (aug-TZ2) and 163 (ccGRB-Q) steps.
- At `EPS_SCF 1.0E-7` the same runs also converge 490 of 490, with fewer steps (median 24.5 with a band gap and 28.5 without; maximum 74 and 156).

**Why `EPS_SCF 1.0E-8`.** Every run reaches `EPS_SCF 1.0E-8`. At `EPS_SCF 1.0E-9` the setting converges 487 of 490 runs. In the other three runs the SCF error stops decreasing before it reaches 10⁻⁹ (a residual floor), and the run ends at 300 steps:
- Al(111) slab with ccGRB-Q;
- Pd(111) slab with aug-DZ2;
- SrTiO₃ with aug-TZ2.

**Why `EPS_EIGVAL` is needed.** Without the overlap filtering, Broyden mixing (α 0.2, β 0.5 bohr⁻¹, 300 K, `EPS_SCF 1.0E-7`) converges 460 of 486 runs; with the filtering it converges 486 of 486 (320 with a band gap, 166 without). In 20 of the 26 failures CP2K does not converge. These are nearly linearly dependent basis sets:
- cc-pVQZ in dense solids (Si, amorphous Si, diamond, SiC, LiF, MgO, Al₂O₃, bulk Al and Al(111); also displaced Si, amorphous Si, MgO and bulk Al);
- ccGRB-Q for Al₂O₃, LiF, SrTiO₃, Li and bulk Al (bulk Al also displaced);
- aug-DZ2 for Pd(111).

The other six runs without filtering stop at `EPS_SCF 1.0E-7` 0.01–0.22 meV/atom above the reference energy, more than the tolerance below: displaced Si with DZVP (0.013) and TZVP (0.018), bulk Al with DZVP (0.15) and TZVP (0.22), Au₃₈ with ccGRB-Q (0.11) and bulk Na with aug-DZ2 (0.11).

With cc-pVQZ and no filtering, the diagonalisation can even end far *below* the true energy (collapse).

**Effect of the filtering on the energy** (recommended setting at `EPS_SCF 1.0E-8`; energy minus the reference energy of the same basis set without filtering; largest value per basis set):
- DZVP 0.03 meV/atom, TZVP 0.02 meV/atom, TZV2P 0.15 meV/atom.
- aug-DZ2: 0.09 meV/atom, except Pd(111) (172 meV/atom).
- aug-TZ2: 3.29 meV/atom (GaN).
- cc-pVQZ: 2.41 meV/atom (LiF).
- ccGRB-Q: 1.99 meV/atom (Al₂O₃).

**Known problem: Pd(111) with aug-DZ2.** The run converges at `EPS_SCF 1.0E-8`, but the filtering raises the energy by 172 meV/atom. Without filtering, and with `EPS_EIGVAL 1.0E-7`, the SCF does not converge within 300 steps. CP2K measures the SCF error as the largest change of a density-matrix element in the atomic-orbital basis, and these elements are noisy in the nearly dependent directions of the basis set. No setting tested gives both convergence and the unfiltered energy here. Pd(111) with aug-TZ2 no longer has this problem: with the refitted Pd basis set (see "Changes on 4 December 2026") the filtering changes its energy by less than 0.002 meV/atom.

**Origin of the mixing parameters.** α 0.15, β 0.4 bohr⁻¹ come from the scan of this benchmark (section "Variation of the Broyden parameters"). The CP2K forum suggests a different setting for metals: Broyden α 0.1, β 1.5, NBROYDEN 8, 300 K.
- Sources: J. Hutter, 1 Dec 2009, [Rh(111) surface](https://groups.google.com/g/cp2k/c/MXYYuJmf1s0); M. Iannuzzi, 4 Oct 2011, [metallic systems](https://groups.google.com/g/cp2k/c/OQczYEVvpME).
- That setting converges 451 of 486 runs at `EPS_SCF 1.0E-7` (297 of 320 with a band gap, 154 of 166 without) and needs about twice as many SCF steps (median 56 with a gap, 52 without).

**CP2K defaults converge far less often** (`EPS_SCF 1.0E-7`):

| CP2K default setting | Runs converged |
|---|---|
| OT | 133 of 320 runs with a gap |
| Diagonalisation | 219 of 320 runs with a gap |
| Smearing with the default mixing | 43 of 166 runs without a gap |

**Not in this test set:**
- aug-ccGRB-Q is not in the test set: bulk Cu (108 atoms) ran out of memory, and without overlap filtering the Cholesky decomposition aborted.
- 23 community solids are magnetic and are counted in the magnetic set (separate folder, later): `Fe_fcc_AFM_acwf`, `Ni111_slab_100`, `Li28_chain`, `Ti3C2O2_glucose`, `Si64_amorphous`, `C2H2_Cu100`, `Si100_slab`, `Au111_anion`, `NiSn_interface`, `Fe_bcc_AFM`, `Ni_fcc_FM`, `Co_fcc_FM`, `ZrZn2_FM`, `RuO2_AFM`, `MnO2_beta_AFM`, `LiC6`, `NiOH2_AAFM`, `LiCoO2_001_slab`, `FeN4_graphene`, `CO_Pt111`, `TbN_FM`, `SrFe12O19_ferri_U`, `CoFe2O4_ferri_U`.

## Changes on 4 December 2026

Two errors in the inputs were found. All runs of the affected systems and basis sets were recomputed.

- **Na inputs were wrong.** Na was run with the pseudopotential GTH-PBE-q1 (1 valence electron), but with the aug-DZ2 and aug-TZ2 basis sets, which are fitted for Na with 9 valence electrons. This affected bulk Na and NaCl in water with these two basis sets, main and displaced structures. All their runs were recomputed with GTH-PBE-q9.
- **Refitted basis sets.** [cp2k/cp2k#6680](https://github.com/cp2k/cp2k/pull/6680) refitted the aug-TZ2 basis sets of Al, Fe and Pd. All aug-TZ2 runs of Al(111), Al₂O₃, bulk Al (main and displaced), ferrocene (main and displaced) and Pd(111) were recomputed with the basis-set file of the current CP2K master. With the new Pd set the total energy of Pd(111) is 0.88 eV/atom lower.
- Every run of an affected system and basis set was recomputed, for every setting, and replaces the old run, so no reference energy mixes two basis-set files. 619 old runs were replaced.
- **MoS₂ with ccGRB-Q is back** (main and displaced). CP2K could not read the Mo ccGRB-Q basis set before; this was fixed in [cp2k/cp2k#6649](https://github.com/cp2k/cp2k/pull/6649).
- **Na with ccGRB-Q was added**: bulk Na and NaCl in water, main and displaced (4 runs per setting). The Na ccGRB-Q set exists only for 9 valence electrons, so these runs were missing before.
- **New scan of the Broyden parameters to `EPS_SCF 1.0E-9`** (20 settings, names ending in `_scf1.0E-9`) and a new column `eps_scf` in `results/all_runs.csv`: each of these runs is evaluated at `EPS_SCF` 1.0E-7, 1.0E-8 and 1.0E-9.
- **Run counts.** The settings computed to `EPS_SCF 1.0E-7` have 486 runs each (320 with a band gap, 166 without; before 484, the two MoS₂ ccGRB-Q runs were added). The 20 settings of the scan to `EPS_SCF 1.0E-9` have 490 runs each (322 with a band gap, 168 without): the four Na ccGRB-Q runs were computed only with these 20 settings.
- **`closed_shell/runs/`** now holds the 490 runs of the new recommended setting (before: Broyden α 0.2, β 0.5). In three inputs the old names of the Fe and Pd aug-DZ2 sets (`aug-DZ2-MOLOPT-PBE-GTH-q16`, `-q18`) were replaced by the current CP2K names (`aug-DZVP-MOLOPT-GTH-q16-tier-2`, `-q18-tier-2`); exponents and coefficients are identical. Absolute paths of the basis-set files in the inputs were replaced by the file names.
- **Molecule set: 122 calculations recomputed.** The 122 aug-TZVP-MOLOPT-GTH tier 2 calculations of the molecule set that had read basis sets from an older version of `BASIS_AUG_MOLOPT_GTH` (different sets for Al, K, Fe, Pd, Rh and Re) were recomputed with the file of the current CP2K master, with the same setting and the same layout (8 MPI ranks × 4 OpenMP threads), and replace the old runs. Before: 1446 of 1447 converged (Re₂ with aug-TZVP-MOLOPT-GTH tier 2 did not), 1432 of 1447 with a converged first SCF; after: 1447 of 1447 and 1434 of 1447.
- The recommendation changed from Broyden α 0.2, β 0.5 at `EPS_SCF 1.0E-7` to α 0.15, β 0.4 at `EPS_SCF 1.0E-8`. All figures except the comparison with Quantum ESPRESSO were regenerated.

## Comparison of SCF settings

All counts in this section are at `EPS_SCF 1.0E-7`, for the settings with 486 runs.

### Systems with a band gap

The figure below shows the same 320 runs for every setting, one bar per basis set (legend: runs per basis set; numbers at the bars: runs converged of runs computed, where not all converge). The first setting is the recommended one (α 0.15, β 0.4), evaluated at `EPS_SCF 1.0E-7` like all other settings.
- (a) SCF runs converged;
- (b) SCF steps of the converged runs (box: 25–75 %, line: median, whiskers: minimum and maximum).

α is the mixing parameter and β the Kerker damping wave vector in bohr⁻¹. Runs of the OT and default settings that were still running after 60–120 min (the time limit per run) count as not converged.

![Systems with a band gap](closed_shell/figures/converged_gap.png)

Runs converged, of 320: Broyden α 0.2, β 0.5 at 1000 K without filtering 305; the same without smearing 300; OT with DIIS, FULL_ALL and IRAC 311; OT with DIIS and FULL_SINGLE_INVERSE 305.

### Metals and semimetals

The figure below shows the same 166 runs (metals, graphene, graphite and the metallic (5,5) carbon nanotube), all with Fermi–Dirac smearing, one bar per basis set. The first setting is again the recommended one, evaluated at `EPS_SCF 1.0E-7`.

![Systems without a band gap](closed_shell/figures/converged_nogap.png)

Runs converged, of 166: Broyden α 0.2, β 0.5 at 1000 K without filtering 156; Kerker mixing α 0.2, β 1.5 at 300 K 62.

### Basis sets and overlap filtering

The figure below shows Broyden mixing (α 0.2, β 0.5 bohr⁻¹, 300 K, `EPS_SCF 1.0E-7`) per basis set, without overlap filtering and with `EPS_EIGVAL` 1.0E-5 (computed for part of the runs only), 1.0E-6 and 1.0E-7:
- (a) SCF runs converged;
- (b) energy change caused by the filtering (μeV/atom; 1000 μeV = 1 meV).

![Basis sets and overlap filtering](closed_shell/figures/basis_filter.png)

For this mixing, `EPS_EIGVAL 1.0E-6` changes the energy by at most 0.15 meV/atom (DZVP), 0.22 (TZVP), 0.16 (TZV2P), 0.11 (aug-DZ2, except Pd(111) with 172), 3.29 (aug-TZ2, GaN), 2.39 (cc-pVQZ, LiF) and 6.91 meV/atom (ccGRB-Q, SrTiO₃).

`EPS_EIGVAL 1.0E-7` changes the energies less (at most 0.6 meV/atom), but converges only 481 of 486 runs: it does not converge Pd(111) with aug-DZ2, Li and LiF with ccGRB-Q, and Al(111) and bulk Al with cc-pVQZ.

### Variation of the Broyden parameters

The figure below shows the mean number of SCF steps at `EPS_SCF 1.0E-8` for the 20 points α = 0.1, 0.15, 0.2, 0.25, 0.3 and β = 0.3, 0.4, 0.5, 0.6 bohr⁻¹ (300 K, `CHOLESKY OFF`, `EPS_EIGVAL 1.0E-6`), with 490 runs per point. The mean includes only the 486 runs that converge for all 20 points, so every point averages the same runs; the number in brackets is the number of runs that do not converge. (a) all runs, (b) systems with a band gap, (c) metals and semimetals.

![Broyden alpha and beta](closed_shell/figures/alpha_beta.png)

- With β 0.4, all 490 runs converge for α 0.1, 0.15 and 0.2 (40.9, 38.2 and 37.5 steps on average). With α 0.25 and α 0.3, SrTiO₃ with aug-TZ2 does not reach `EPS_SCF 1.0E-8`.
- α 0.2, β 0.5, the earlier recommendation, converges 489 of 490 runs (bulk Mg with aug-TZ2 does not reach `EPS_SCF 1.0E-8`) and needs 39.4 steps on average.
- β 0.3 needs fewer steps on average (33.8–36.8) and fails once (α 0.25), but its slowest runs need up to 223 steps (with a band gap) and 262 steps (without), compared with 163 and 177 for α 0.15, β 0.4.
- Systems with a band gap converge faster with larger α and smaller β (34.1 → 23.8 steps from α 0.15, β 0.4 to α 0.3, β 0.3); metals and semimetals get slower (46.1 → 53.2 steps).

### Comparison with Quantum ESPRESSO

The converged CP2K results were compared with Quantum ESPRESSO 7.3.1, using the same GTH-PBE pseudopotentials, the same structures and the Γ point. With aug-TZ2 the results agree as follows:

| Quantity | Systems | Agreement |
|---|---|---|
| HOMO–LUMO gap | Si, GaAs, MoS₂, liquid water, bulk MgO, MgO(100)/water | within 5 meV |
| HOMO–LUMO gap | MgO(100) | 52 meV |
| Electron density | all seven systems with a gap | 0.3–0.5 % of the electrons distributed differently |

The remaining 52 meV for MgO(100) come from the CP2K basis set, not from the QE cutoff (the QE gap changes by 3 meV from 400 to 600 Ry): the lowest conduction state of the free surface extends into the vacuum and needs diffuse functions. cc-pVQZ, which has no diffuse functions, differs by 143 meV. A test confirms this: with one layer of ghost atoms (Mg and O basis functions without nuclei) 2.1 Å above and below the slab, the difference drops from 52 to 0.5 meV (point "aug-TZ2 + ghost layer" in the figure).

QE uses the highest plane-wave cutoff that converged (200–800 Ry; MgO needs 600–800 Ry). In panel (a), metals and graphene are left out; the axis is logarithmic on both sides and linear between −1 and 1 meV.

![CP2K vs Quantum ESPRESSO](closed_shell/figures/qe_compare.png)

## Molecule set

Folder [`molecules/`](molecules) holds a second test: spin-polarised SCF runs of small molecules, many of them with transition metals.

**How the set was fixed.** [`molecules/full_set_1447.txt`](molecules/full_set_1447.txt) lists all 1447 calculations of 506 molecules. The set contains every calculation of three sources (all 480 diatomic molecules, all 26 hard geometries, all 19 community molecules); no calculation was removed. 305 of the calculations had already been run on 1 December 2026 with the same setting; 84 of them were recomputed on 4 December 2026 (section "Changes on 4 December 2026") and are listed with `run` = 0164 in `results.csv`, so 221 rows carry `run` = 0092. The file was written on 4 December 2026, before the remaining 1142 calculations (run 0163) were submitted. The set contains:
- 480 diatomic molecules with TZV2P-MOLOPT-PBE-GTH (480 calculations), aug-TZVP-MOLOPT-GTH tier 2 (447) and ccGRB-Q (480): 1407 calculations. The 33 diatomic molecules without an aug-TZVP-MOLOPT-GTH tier 2 calculation are all molecules with Os, Po, At, Rn or Xe, because the file BASIS_AUG_MOLOPT_GTH of the current CP2K master (8c076d70b8) has no aug-TZVP-MOLOPT-GTH set for these elements: Os₂, OsBr, OsC, OsCl, OsF, OsH, OsLi, OsN, OsO, OsS, Po₂, PoBr, PoCl, PoF, PoH, PoLi, PoN, PoO, PoS, AtC, AtN, AtO, AtS, Rn₂⁺, RnC⁺, RnN⁺, RnO⁺, RnS⁺, Xe₂⁺, XeC⁺, XeN⁺, XeO⁺, XeS⁺;
- 26 hard geometries with the same three basis sets: 75 calculations (no aug-TZVP-MOLOPT-GTH tier 2 calculation for XeS⁺, RnO⁺ and XeC⁺, for the same reason), of which 54 are identical to inputs of the diatomic molecules and are counted once, so 21 more calculations;
- 19 community molecules with TZV2P-MOLOPT-PBE-GTH: 19 calculations.

**Setting** (spin-polarised, one run from the atomic guess): diagonalisation with Broyden mixing with one common history for density and magnetisation, `ALPHA 0.2`, `BETA 0.5`, `NBUFFER 32`, `ALPHA_MAG 0.8`, `BETA_MAG 0`, no smearing, `EPS_SCF 1.0E-7`, `MAX_SCF 300` (community molecules 600), plus `STABILITY_CHECK` and `TRAH ON`. These two keywords are not in the current CP2K master. They need a CP2K development branch (revision 42265d8a0). When an SCF stops at `MAX_SCF`, the stability step lowers the energy by orbital rotations, and a second SCF starts from there within the same run.

**Result:**
- **1447 of 1447** calculations converge by the rule "the last SCF of the run converged".
- **1434 of 1447** converge if no SCF of the run may end unconverged: in 13 runs the first SCF stopped at `MAX_SCF`.

The 13 runs whose first SCF did not converge (in all 13 the second SCF converged and the final state is stable):

| Molecule | Basis set |
|---|---|
| AuO | aug-TZVP-MOLOPT-GTH tier 2 |
| ClNe⁺ | ccGRB-Q |
| IrO | TZV2P-MOLOPT-PBE-GTH |
| IrS | ccGRB-Q |
| Mo₂ | ccGRB-Q |
| NbN | ccGRB-Q |
| OsO | ccGRB-Q |
| RhBr | aug-TZVP-MOLOPT-GTH tier 2 |
| Ta₂ | ccGRB-Q |
| TcF | aug-TZVP-MOLOPT-GTH tier 2 |
| TcF | ccGRB-Q |
| TiH | aug-TZVP-MOLOPT-GTH tier 2 |
| Ti₂ | TZV2P-MOLOPT-PBE-GTH |

[`molecules/results.csv`](molecules/results.csv) has one row per calculation: group, molecule, basis set, `ended`, `converged`, `first_scf_converged`, SCF steps and final energy; the column `run` names the run series (0092: 1 December, 0163 and 0164: 4 December 2026). [`molecules/runs/`](molecules/runs) holds the CP2K input and output of all 1447 calculations; the inputs read the basis-set files `BASIS_MOLOPT_UZH`, `BASIS_MOLOPT_UCL` (only the Ce atom), `BASIS_AUG_MOLOPT_GTH` and `BASIS_ccGRB_UZH` of the current CP2K master and `closed_shell/BASIS_ccGTO_YE`. [`molecules/molecule_set_results.py`](molecules/molecule_set_results.py) is the script that wrote `results.csv` and `runs/` from the run folders.

## Definitions

- **SCF step**: one diagonalisation of the Kohn–Sham matrix and one density update, i.e. one line of the CP2K SCF output.
- **Converged** (closed-shell set): a run counts as converged only if both conditions hold:
  1. CP2K reports SCF convergence at the stated `EPS_SCF` within 300 SCF steps;
  2. the final energy agrees with the reference energy of the same system and basis set within 0.01 meV/atom (with gap) or 0.1 meV/atom (without gap), so the SCF did not end in a wrong state.
- **Reference energy**: the lowest final energy that at least two different settings reproduce in the same basis set. A single lower energy (collapse in a nearly singular basis) is not used.
- **Filtered runs** (`EPS_EIGVAL`) solve the problem in a slightly smaller basis. They count as converged if CP2K converged and their energy is not more than 1 meV/atom below the unfiltered reference.
- **`EPS_SCF` of a result**: the 20 settings ending in `_scf1.0E-9` were computed with `EPS_SCF 1.0E-9` (the inputs in `runs/` show 1.0E-9). A run with a larger `EPS_SCF` is identical up to the first SCF step whose SCF error lies below that value, where it stops; convergence, SCF steps and energy for `EPS_SCF` 1.0E-7 and 1.0E-8 are taken at that step. All other settings have results at `EPS_SCF 1.0E-7` only.

## Test set and method

**Method:**
- PBE with GTH-PBE pseudopotentials (`POTENTIAL_UZH`).
- `CUTOFF` 600 Ry, `REL_CUTOFF` 60 Ry, Γ point. `EPS_DEFAULT 1.0E-15` in the scan to `EPS_SCF 1.0E-9` (the inputs in `runs/`), `EPS_DEFAULT 1.0E-12` in the settings computed to `EPS_SCF 1.0E-7`.
- CP2K 2026.2 development version (revision 107f6cbd5c of 22 Nov 2026), built on Noctua 2 and Otus (PC2, Paderborn); the same input gives the same energy on both machines to 3 × 10⁻⁵ meV. The runs recomputed or added on 4 December 2026 (Na with aug-DZ2, aug-TZ2 and ccGRB-Q; Al, ferrocene and Pd(111) with aug-TZ2) use revision b97038e937.
- Na: GTH-PBE-q9 with aug-DZ2, aug-TZ2 and ccGRB-Q (these Na basis sets exist only for 9 valence electrons), GTH-PBE-q1 with the other basis sets.

**Systems:** 49 systems with 5–192 atoms, listed in [`closed_shell/systems.csv`](closed_shell/systems.csv):

| Set | Systems | Content |
|---|---|---|
| `stage1` | 25 | molecules, liquids, bulk, 2D, slabs, interfaces with water, metals; used to choose the settings |
| `validation` | 24 | further systems, never used to choose the settings |
| `displaced` | 25 | the `stage1` structures with every atom displaced randomly by up to 0.1 Å |

**Basis sets:**

| Basis set label | CP2K basis set | Systems |
|---|---|---|
| DZVP, TZVP | `DZVP-`/`TZVP-MOLOPT-PBE-GTH` | all 49 systems and 25 displaced structures (74 runs per setting) |
| TZV2P | `TZV2P-MOLOPT-PBE-GTH` | all (74) |
| aug-DZ2 | `aug-DZVP-MOLOPT-GTH-tier-2` (file `BASIS_AUG_MOLOPT_GTH`) | all (74) |
| aug-TZ2 | `aug-TZVP-MOLOPT-GTH-tier-2` (file `BASIS_AUG_MOLOPT_GTH`) | all (74) |
| ccGRB-Q | `ccGRB-Q` | all (74) in the scan to `EPS_SCF 1.0E-9`; all except the systems with Na (70) in the settings computed to `EPS_SCF 1.0E-7` |
| cc-pVQZ | `cc-pVQZ-GTH` (Ye and Berkelbach, [github.com/hongzhouye/ccgto](https://github.com/hongzhouye/ccgto); converted file `closed_shell/BASIS_ccGTO_YE`) | all 31 systems and 15 displaced structures with elements H–Ar (46) |

**Runs:** each run is one system in one basis set with one setting: 490 runs with the recommended setting and 20942 runs in total for all settings. `all_runs.csv` has 40542 rows, because each run of the scan to `EPS_SCF 1.0E-9` has three rows (`eps_scf` 1e-7, 1e-8, 1e-9).

## Files

| Path | Content |
|---|---|
| `closed_shell/runs/<set>/<system>/<basis>/run.inp`, `run.out` | CP2K input and output of all 490 runs with the recommended setting, computed with `EPS_SCF 1.0E-9` (`larger_basis`: all basis sets computed after the first stage, i.e. TZV2P, aug-DZ2, aug-TZ2, ccGRB-Q, cc-pVQZ, and DZVP, TZV2P, aug-DZ2 for the `validation` systems) |
| `closed_shell/results/all_runs.csv` | All runs of all settings: set, system, basis, setting, `eps_scf` (the `EPS_SCF` at which the row is evaluated), class (`gap`/`nogap`), atoms, CP2K converged (0/1), SCF steps, energy minus reference (meV/atom), converged by the definition above (0/1) |
| `closed_shell/systems.csv` | The 49 systems with set, group, class, number of atoms and charge |
| `closed_shell/BASIS_ccGTO_YE` | cc-pVQZ basis sets in CP2K format |
| `molecules/full_set_1447.txt` | The 1447 calculations of the molecule set, written on 4 December 2026 after the 305 calculations of 1 December and before the other 1142 were submitted |
| `molecules/results.csv` | One row per calculation of the molecule set |
| `molecules/runs/<group>/<molecule>/<basis>/run.inp`, `run.out` | CP2K input and output of all 1447 calculations of the molecule set |
| `molecules/molecule_set_results.py` | Script that wrote `results.csv` and `runs/` |

**Naming of settings in `all_runs.csv`:**
- `smear300_` / `smear1000_`: Fermi–Dirac smearing at 300 K or 1000 K.
- `diag_`: diagonalisation without smearing.
- `broyden_a0.15_b0.4_nb8`: Broyden mixing, α 0.15, β 0.4, NBUFFER 8 (likewise for the other α, β).
- `kerker_`: Kerker mixing.
- `_eigval1.0E-6`: `CHOLESKY OFF`, `EPS_EIGVAL 1.0E-6`.
- `_scf1.0E-9`: computed with `EPS_SCF 1.0E-9` and evaluated at `eps_scf` 1e-7, 1e-8 and 1e-9. The recommended setting is `smear300_broyden_a0.15_b0.4_nb8_eigval1.0E-6_scf1.0E-9` at `eps_scf` 1e-8.
- `ot_diis_full_all_gap0.01_irac_20x15`: OT with DIIS, preconditioner FULL_ALL, `ENERGY_GAP 0.01`, `ALGORITHM IRAC`, 20 inner steps × 15 outer steps.
- `*_cp2k_default`: the CP2K defaults.

To run an input, set `EPS_SCF 1.0E-8` for the recommended setting. The inputs name the basis-set and potential files without a path: `BASIS_MOLOPT_UZH`, `BASIS_MOLOPT_UCL`, `BASIS_AUG_MOLOPT_GTH`, `BASIS_ccGRB_UZH` and `POTENTIAL_UZH` are in the data directory of the current CP2K master, and `BASIS_ccGTO_YE` is in `closed_shell/`.
