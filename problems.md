# Problematic runs and basis sets

This file lists the runs of the non-magnetic test set (folder `closed_shell/`) and of the molecule set that caused problems, each with the facts and the way to solve it. Unless stated otherwise, the numbers are for the recommended setting of the [README](README.md) (Broyden mixing α 0.15, β 0.4 bohr⁻¹, 300 K, `CHOLESKY OFF`, `EPS_EIGVAL 1.0E-6`) at `EPS_SCF 1.0E-8`. The reference energy of a system and basis set is the energy without overlap filtering ([details.pdf](details.pdf)).

## 1. Pd(111) slab with aug-DZVP-MOLOPT-GTH tier 2: the filtering raises the energy by 172 meV/atom

- **Facts.** The run converges at `EPS_SCF 1.0E-8`, but its energy is 172 meV/atom above the energy without filtering. For all other systems this basis set changes the energy by at most 0.09 meV/atom. Without filtering, and with `EPS_EIGVAL 1.0E-7`, the SCF does not converge within 300 steps. No setting tested gives both convergence and the energy without filtering.
- **Same problem, already solved, for aug-TZVP-MOLOPT-GTH tier 2.** With the old Pd set of this basis-set family, which had two nearly equal diffuse exponents (0.0578 and 0.0656), the filtering raised the Pd(111) energy by 113 meV/atom. [cp2k/cp2k#6680](https://github.com/cp2k/cp2k/pull/6680) refitted the Pd set (exponent 0.0578 replaced by 0.05, all contraction coefficients refitted). With the refitted set the filtering changes the energy by less than 0.002 meV/atom and the run converges also without filtering.
- **Solution.** Refit the aug-DZVP-MOLOPT-GTH tier 2 set of Pd in the same way. Until then, use aug-TZVP-MOLOPT-GTH tier 2 for Pd.

## 2. Three runs do not reach `EPS_SCF 1.0E-9`

- **Facts.** At `EPS_SCF 1.0E-9` the recommended setting converges 487 of 490 runs. In three runs the SCF error stops decreasing before it reaches 10⁻⁹, and the run ends at 300 steps: Al(111) slab with ccGRB-Q, Pd(111) slab with aug-DZVP-MOLOPT-GTH tier 2, and SrTiO₃ with aug-TZVP-MOLOPT-GTH tier 2. All three reach `EPS_SCF 1.0E-8`. The cause of this lower limit of the SCF error was not determined.
- **Solution.** Use `EPS_SCF 1.0E-8`, which all 490 runs reach.

## 3. Energy change by the overlap filtering

- **Facts.** `EPS_EIGVAL 1.0E-6` removes the nearly linearly dependent part of the basis set, so the energy rises slightly. Largest energy change of each basis set (energy with filtering minus reference energy):

  | Basis set | Largest change (meV/atom) | System |
  |---|---|---|
  | DZVP-MOLOPT-PBE-GTH | 0.03 | |
  | TZVP-MOLOPT-PBE-GTH | 0.02 | |
  | TZV2P-MOLOPT-PBE-GTH | 0.15 | |
  | aug-DZVP-MOLOPT-GTH tier 2 | 0.09 | all systems except Pd(111), see 1. |
  | aug-TZVP-MOLOPT-GTH tier 2 | 3.29 | GaN |
  | cc-pVQZ-GTH | 2.41 | LiF |
  | ccGRB-Q | 1.99 | Al₂O₃ |

- **Solution.** For the three MOLOPT-PBE-GTH basis sets and aug-DZVP-MOLOPT-GTH tier 2 the change is negligible. For the three largest basis sets, check the energy change for the own system when energy differences of a few meV/atom matter. `EPS_EIGVAL 1.0E-7` changes the energies less (at most 0.6 meV/atom, tested with Broyden α 0.2, β 0.5 at `EPS_SCF 1.0E-7`), but converges only 481 of 486 runs (see 4.).

## 4. Runs that fail without overlap filtering

- **Facts.** Without the filtering, Broyden mixing (α 0.2, β 0.5 bohr⁻¹, 300 K, `EPS_SCF 1.0E-7`) converges 460 of 486 runs; with `EPS_EIGVAL 1.0E-6` it converges 486 of 486.
- In 20 of the 26 failures CP2K does not converge. These are nearly linearly dependent basis sets:
  - cc-pVQZ-GTH in dense solids: Si, amorphous Si, diamond, SiC, LiF, MgO, Al₂O₃, bulk Al and Al(111); also displaced Si, amorphous Si, MgO and bulk Al;
  - ccGRB-Q for Al₂O₃, LiF, SrTiO₃, Li and bulk Al (bulk Al also displaced);
  - aug-DZVP-MOLOPT-GTH tier 2 for Pd(111).
- The other six runs stop at `EPS_SCF 1.0E-7` 0.01–0.22 meV/atom above the reference energy, which is more than the tolerance of a converged run: displaced Si with DZVP-MOLOPT-PBE-GTH (0.013) and TZVP-MOLOPT-PBE-GTH (0.018), bulk Al with DZVP-MOLOPT-PBE-GTH (0.15) and TZVP-MOLOPT-PBE-GTH (0.22), Au₃₈ with ccGRB-Q (0.11) and bulk Na with aug-DZVP-MOLOPT-GTH tier 2 (0.11).
- With cc-pVQZ-GTH and no filtering, the diagonalisation can also end far below the true energy.
- With `EPS_EIGVAL 1.0E-7` five runs do not converge: Pd(111) with aug-DZVP-MOLOPT-GTH tier 2, Li and LiF with ccGRB-Q, and Al(111) and bulk Al with cc-pVQZ-GTH.
- **Solution.** Always use `CHOLESKY OFF` with `EPS_EIGVAL 1.0E-6`, as in the recommended setting.

## 5. Other Broyden parameters

- **Facts.** In the scan of α (0.1–0.3) and β (0.3–0.6 bohr⁻¹) at `EPS_SCF 1.0E-8`, with 490 runs per point, 10 of the 20 points converge all 490 runs. With β 0.4, SrTiO₃ with aug-TZVP-MOLOPT-GTH tier 2 does not reach `EPS_SCF 1.0E-8` for α 0.25 and α 0.3. With α 0.2, β 0.5, bulk Mg with aug-TZVP-MOLOPT-GTH tier 2 does not reach it. β 0.3 needs fewer steps on average, but its slowest runs need up to 223 steps (with a band gap) and 262 steps (without), compared with 163 and 177 for α 0.15, β 0.4. Why these single runs fail was not determined.
- **Solution.** Use α 0.15, β 0.4.

## 6. Runs with the most SCF steps

- **Facts.** The Pt(111)/water interface needs the most steps: 177 with TZVP-MOLOPT-PBE-GTH, 174 with aug-DZVP-MOLOPT-GTH tier 2, 165 with aug-TZVP-MOLOPT-GTH tier 2 and 163 with ccGRB-Q; the median of all runs without a band gap is 33.5. The cause was not determined.
- **Solution.** None is needed for convergence, since the runs converge within `MAX_SCF 300`. A faster setting for this system was not searched for, because the test allows no tuning for single systems.

## 7. HOMO–LUMO gap of the MgO(100) slab compared with Quantum ESPRESSO

- **Facts.** With aug-TZVP-MOLOPT-GTH tier 2 the gap of the MgO(100) slab differs by 52 meV from Quantum ESPRESSO; for the other six systems the difference is within 5 meV. The Quantum ESPRESSO gap changes by only 3 meV from 400 to 600 Ry cutoff, so the difference comes from the CP2K basis set: the lowest conduction state of the free surface extends into the vacuum and needs diffuse functions. cc-pVQZ-GTH, which has no diffuse functions, differs by 143 meV.
- **Solution.** One layer of ghost atoms (Mg and O basis functions without nuclei) 2.1 Å above and below the slab reduces the difference from 52 to 0.5 meV.

## 8. Basis sets that could not be tested

- **aug-ccGRB-Q** is not in the test set: bulk Cu (108 atoms) ran out of memory, and without overlap filtering the Cholesky decomposition aborted. No solution was tested.
- **cc-pVQZ-GTH** is computed for 31 of the 49 systems (46 of 74 runs per setting), because the basis-set file does not contain all elements of the other systems. Solution: basis sets for the missing elements.
- **aug-TZVP-MOLOPT-GTH tier 2 for Os, Po, At, Rn and Xe.** The file `BASIS_AUG_MOLOPT_GTH` of the current CP2K master (8c076d70b8) has no set for these elements, so 33 diatomic molecules of the molecule set have no calculation with this basis set. Solution: fit the sets for these five elements.

## 9. Molecule set: 13 runs whose first SCF did not converge

- **Facts.** All 1447 calculations of the molecule set converge by the rule "the last SCF of the run converged". In 13 runs the first SCF stopped at `MAX_SCF`; the stability check then lowered the energy by orbital rotations, the second SCF of the same run converged, and the final state is stable. Why the first SCF does not converge in these runs was not determined.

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

- **Solution.** `STABILITY_CHECK` and `TRAH ON`, as used in all runs of the molecule set. These two keywords are not in the current CP2K master; they need a CP2K development branch (revision 42265d8a0).

## 10. Errors in the inputs, corrected on 4 December 2026

- **Na: pseudopotential and basis set did not match.** Na was run with the pseudopotential GTH-PBE-q1 (1 valence electron) together with aug-DZVP-MOLOPT-GTH tier 2 and aug-TZVP-MOLOPT-GTH tier 2, which are fitted for Na with 9 valence electrons. This affected bulk Na and NaCl in water. Solution: these basis sets and ccGRB-Q of Na are used with GTH-PBE-q9; all runs concerned were recomputed.
- **Old aug-TZVP-MOLOPT-GTH tier 2 sets of Al, Fe and Pd.** [cp2k/cp2k#6680](https://github.com/cp2k/cp2k/pull/6680) refitted these sets. All runs of Al(111), Al₂O₃, bulk Al, ferrocene and Pd(111) with this basis set were recomputed with the file of the current CP2K master, for every setting. With the new Pd set the total energy of Pd(111) is 0.88 eV/atom lower.
- **Mo with ccGRB-Q could not be read by CP2K.** This was fixed in [cp2k/cp2k#6649](https://github.com/cp2k/cp2k/pull/6649); MoS₂ with ccGRB-Q is in the test set.
- In total 619 old runs were replaced, so that no reference energy mixes two basis-set files.
