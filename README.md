# CP2K optimization of SCF settings

This repository tests which CP2K SCF setting converges every system of a broad test set in **one single run from `SCF_GUESS ATOMIC`**: no restarts, no two-step runs, and no tuning for single systems. The test set contains molecules, liquids, crystals, surfaces, interfaces and metals with up to 192 atoms. Every system is computed in every basis set from DZVP-GTH-MOLOPT up to aug-TZVP-GTH-MOLOPT-tier2 and ccGRB-Q, plus cc-pVQZ.

The current set covers 26 elements (Ag, Al, As, Au, B, C, Ca, Cl, Cu, F, Fe, Ga, H, Li, Mg, Mo, N, Na, O, Pd, Pt, S, Si, Sr, Ti, Zn); an extension to all elements, including lanthanides and actinides, is planned.

Folders:
- [`closed_shell/`](closed_shell): the non-magnetic systems of this README, with the CP2K inputs and outputs of all runs of the recommended setting.
- [`molecules/`](molecules): spin-polarised molecule calculations.
- [`magnetic/`](magnetic): spin-polarised dimers, crystals, Heusler compounds, oxides and metal slabs with water, and further solid-state test sets, with inputs, outputs and tables of all calculations.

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

Use the same setting for insulators and metals, and for small and large basis sets.

## Result (non-magnetic systems)

This setting converges **490 of 490 runs** of the non-magnetic systems at `EPS_SCF 1.0E-8`: 322 of 322 runs with a band gap and 168 of 168 without. Each run is one system in one basis set.

Number of SCF steps at `EPS_SCF 1.0E-8`:

| Runs | Median | Maximum |
|---|---|---|
| With a band gap (322) | 28 | 163 |
| Without a band gap (168) | 33.5 | 177 |

The CP2K defaults converge far less often (`EPS_SCF 1.0E-7`):

| CP2K default setting | Runs converged |
|---|---|
| OT | 133 of 320 runs with a band gap |
| Diagonalisation | 219 of 320 runs with a band gap |
| Smearing with the default mixing | 43 of 166 runs without a band gap |

## Magnetic systems

The magnetic systems are a separate test with spin-polarised (UKS) runs; the 490 of 490 above do not include them. A run counts as reached only if it converged and its energy is within 1 meV of the lowest one found for the system and this lowest state is confirmed (by a second CP2K run from another setting or start, or by Quantum ESPRESSO); every run without convergence or without such a reference counts as not reached.

- [`magnetic/`](magnetic) (350 runs: Fe₂ dimers, magnetic and non-magnetic crystals, Heusler compounds, oxides, metal slabs with water; GPW, GAPW and all-electron basis sets): one SCF from the atomic guess, Broyden mixing of spin and charge density in one history (PR [cp2k/cp2k#6754](https://github.com/cp2k/cp2k/pull/6754), now in CP2K), Fermi–Dirac 1000 K (the 15 slab runs: three stages with another build, see [`magnetic/README.md`](magnetic/README.md)). **340 of 350 converged, 245 of 350 reached**; 65 have no independent reference yet.
- [`magnetic/recipe/`](magnetic/recipe) (970 rows: 13 test sets, each listed with its source in [`magnetic/README.md`](magnetic/README.md)): three runs in a row (1000 K, in the sets marked `search` with `SPIN_SEARCH`, a local CP2K change that is not in CP2K; then 10 K and 300 K), each restarted from the one before. **822 of 970 converged, 738 of 970 reached**; 19 systems are not computed yet and count as not reached.

No setting for magnetic systems is recommended yet.

## Comparison with Quantum ESPRESSO

The converged CP2K results were compared with Quantum ESPRESSO 7.3.1 (same GTH-PBE pseudopotentials, same structures, Γ point): panel (a) shows the difference of the HOMO–LUMO gaps, panel (b) the difference of the electron densities for all basis sets.

![CP2K vs Quantum ESPRESSO](closed_shell/figures/qe_compare.png)

## Further information

- [`problems.md`](problems.md) lists the runs and basis sets that caused problems, each with the facts and the way to solve it.
- [`details.pdf`](details.pdf) describes the method, the 49 systems, the definition of a converged run, and the comparison of all SCF settings with figures.
