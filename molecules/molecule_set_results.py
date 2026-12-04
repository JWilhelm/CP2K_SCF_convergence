#!/usr/bin/env python3
"""One result row per calculation of the full molecule set (analysis/molecules_all/data/final/full_set_1447.txt).

Usage: python3 molecule_set_results.py <run folder> <full_set_1447.txt> <out.csv> <runs folder>
Reads 0092_merge_rerun (pairs/<group>/<mol>/<basis>/coupled_diag__stab, community/<mol>) for rows marked in_0092 and
0163_full_set_rerun (<group>/<mol>/<basis>/coupled_diag__stab) for rows marked not_rerun. A calculation recomputed in
0164_molecule_aug_basis_rerun (the 122 aug-TZVP-MOLOPT-GTH tier 2 runs whose basis sets were not those of the current
CP2K master) is taken from there.
Copies run.inp and run.out of every calculation to <runs folder>/<group>/<mol>/<basis>/; in run.inp the absolute paths of
the basis files become file names and the old names of the Co, Ir, Ni and Ru aug-TZVP-MOLOPT-GTH tier 2 sets (same
exponents and coefficients as in the current CP2K master) become the master names.
converged: the run ended and its last SCF ended converged; first_scf_converged: no SCF of the run ended unconverged
(an SCF that stops at MAX_SCF is followed by the stability step and a second SCF).
"""
import csv
import os
import re
import shutil
import sys

STEP = re.compile(r"^\s+\d+\s+(Broy\.|NoMix|TRAH|Diag\.|P_Mix)")
TOTAL = re.compile(r"Total energy:\s+(-?\d+\.\d+)")
RERUN = "0164_molecule_aug_basis_rerun"
BASIS_PATH = re.compile(r"/\S+/inputs/(BASIS_AUG_MOLOPT_GTH|BASIS_ccGRB_UZH|BASIS_ccGTO_YE)(_[0-9a-f]{10})?\b")
OLD_AUG_NAME = re.compile(r"aug-TZ2-MOLOPT-PBE-GTH-q(\d+)")


def run_out(root, group, mol, basis, source, series):
    # a diatomics+hard calculation (byte-identical inputs) was run once, under diatomics or under hard
    folders = ("diatomics", "hard") if source == "diatomics+hard" else (group,)
    for f in folders:
        rerun = os.path.join(root, RERUN, f, mol, basis, "coupled_diag__stab", "run.out")
        if os.path.exists(rerun):
            return rerun
    if series == "in_0092" and group == "community":
        return os.path.join(root, "0092_merge_rerun", "community", mol, "run.out")
    top = ("0092_merge_rerun", "pairs") if series == "in_0092" else ("0163_full_set_rerun",)
    paths = [os.path.join(root, *top, f, mol, basis, "coupled_diag__stab", "run.out") for f in folders]
    return next(p for p in paths if os.path.exists(p))


def main():
    root, set_file, out, runs = sys.argv[1:5]
    rows = []
    for line in open(set_file):
        if line.startswith("#") or not line.strip():
            continue
        group, mol, basis, source, series = line.split()
        path = run_out(root, group, mol, basis, source, series)
        text = open(path).read()
        inp = open(os.path.join(os.path.dirname(path), "run.inp")).read()
        old = {m.group(1) for m in re.finditer(r"&KIND\s+([A-Za-z]+)[^&]*BASIS_SET\s+(?:ORB\s+)?aug-TZ2-MOLOPT-PBE-GTH", inp)}
        if old - {"Co", "Ir", "Ni", "Ru"}:
            raise RuntimeError(f"{path}: old aug-TZ2 name of {old}, not the master set")
        dest = os.path.join(runs, group, mol, basis)
        os.makedirs(dest, exist_ok=True)
        with open(os.path.join(dest, "run.inp"), "w") as f:
            f.write(OLD_AUG_NAME.sub(r"aug-TZVP-MOLOPT-GTH-q\1-tier-2", BASIS_PATH.sub(r"\1", inp)))
        shutil.copy(path, dest)
        scf_messages = re.findall(r"SCF run (NOT converged|converged)|(SCF and minimisation not converged)", text)
        ended = "PROGRAM ENDED" in text
        last_ok = bool(scf_messages) and scf_messages[-1][0] == "converged"
        first_ok = all(m[0] == "converged" for m in scf_messages)
        steps = sum(bool(STEP.match(x)) for x in text.splitlines())
        energies = TOTAL.findall(text)
        run = "0164" if RERUN in path else "0092" if series == "in_0092" else "0163"
        rows.append([group, mol, basis, source, run, int(ended),
                     int(ended and last_ok), int(ended and first_ok), steps, energies[-1] if energies else ""])
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["group", "molecule", "basis", "source", "run", "ended", "converged", "first_scf_converged",
                    "scf_steps", "final_energy_hartree"])
        w.writerows(rows)
    print(f"{len(rows)} rows, {sum(r[6] for r in rows)} converged, {sum(r[7] for r in rows)} first SCF converged")


if __name__ == "__main__":
    main()
